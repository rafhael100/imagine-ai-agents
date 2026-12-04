<?php
declare(strict_types=1);

// Namespace-local substitutes exercise the production callbacks without ever
// invoking cURL networking. The real extension supplies its option constants.
namespace Imagine\Agents\Integration {
    final class OnepageCurlFixture
    {
        public static int $created = 0;
        public static int $attempts = 0;
        public static int $closed = 0;
        public static array $options = [];
        public static array $headers = [];
        public static array $chunks = [];
        public static int $status = 200;
        public static bool $succeeds = true;
        public static string $url = '';
    }

    function curl_init(?string $url = null): object
    {
        ++OnepageCurlFixture::$created;
        OnepageCurlFixture::$url = $url ?? '';
        return new \stdClass();
    }

    function curl_setopt_array(object $handle, array $options): bool
    {
        OnepageCurlFixture::$options = $options;
        return true;
    }

    function curl_exec(object $handle): bool
    {
        ++OnepageCurlFixture::$attempts;
        foreach (OnepageCurlFixture::$headers as $header) {
            if (OnepageCurlFixture::$options[CURLOPT_HEADERFUNCTION]($handle, $header) !== strlen($header)) {
                return false;
            }
        }
        foreach (OnepageCurlFixture::$chunks as $chunk) {
            if (OnepageCurlFixture::$options[CURLOPT_WRITEFUNCTION]($handle, $chunk) !== strlen($chunk)) {
                return false;
            }
        }
        return OnepageCurlFixture::$succeeds;
    }

    function curl_getinfo(object $handle, int $option): int
    {
        if ($option !== CURLINFO_RESPONSE_CODE) throw new \RuntimeException('unexpected option');
        return OnepageCurlFixture::$status;
    }

    function curl_close(object $handle): void
    {
        ++OnepageCurlFixture::$closed;
    }
}

namespace {
    require_once dirname(__DIR__).'/src/Integration/OnepageResponsesHttpTransport.php';

    use Imagine\Agents\Integration\OnepageCurlFixture as Fixture;
    use Imagine\Agents\Integration\OnepageResponsesHttpTransport as Transport;

    if (!extension_loaded('curl')) throw new RuntimeException('Test runtime requires ext-curl');
    $checks = 0;
    $ok = static function (bool $condition, string $name) use (&$checks): void {
        if (!$condition) throw new RuntimeException('OnePage HTTP transport: '.$name);
        ++$checks;
    };
    $denied = static function (callable $call, string $name) use ($ok): void {
        try {
            $call();
        } catch (RuntimeException $e) {
            $ok($e->getMessage() === 'ONEPAGE_PROVIDER_TRANSPORT_FAILED' &&
                $e->getPrevious() === null, $name);
            return;
        }
        throw new RuntimeException('Transport unexpectedly accepted: '.$name);
    };
    $body = '{"model":"model-fixture-only"}';
    $key = 'fixture-key-never-valid';
    $requestId = 'onepage-'.str_repeat('a', 64);

    foreach (['', '[]', '{', 'null', '"string"', str_repeat(' ', 4097), "{\"x\":\"\xFF\"}"] as $badBody) {
        $denied(static fn() => Transport::post($badBody, $key, $requestId), 'invalid JSON body');
    }
    foreach (['', "bad\r\nInjected: yes", "has space", "tab\tkey", str_repeat('x', 1025)] as $badKey) {
        $denied(static fn() => Transport::post($body, $badKey, $requestId), 'invalid credential syntax');
    }
    foreach (['', 'onepage-x', 'onepage-'.str_repeat('a', 65), $requestId."\r\n"] as $badId) {
        $denied(static fn() => Transport::post($body, $key, $badId), 'invalid client request ID');
    }
    $ok(Fixture::$created === 0 && Fixture::$attempts === 0, 'invalid inputs never create a handle');

    Fixture::$headers = ["HTTP/2 200\r\n", "X-Request-Id: req_fixture_only\r\n", "\r\n"];
    Fixture::$chunks = ['{"o', 'k":true}'];
    $result = Transport::post($body, $key, $requestId);
    $ok($result === ['status' => 200, 'body' => '{"ok":true}', 'requestId' => 'req_fixture_only'],
        'bounded chunks and sanitized request ID returned');
    $ok(Fixture::$attempts === 1 && Fixture::$closed === 1, 'one attempt and cleanup');
    $options = Fixture::$options;
    $ok(Fixture::$url === 'https://api.openai.com/v1/responses' &&
        $options[CURLOPT_PROTOCOLS] === CURLPROTO_HTTPS &&
        $options[CURLOPT_REDIR_PROTOCOLS] === CURLPROTO_HTTPS &&
        $options[CURLOPT_FOLLOWLOCATION] === false && $options[CURLOPT_MAXREDIRS] === 0,
        'fixed HTTPS endpoint, redirects disabled');
    $ok($options[CURLOPT_SSL_VERIFYPEER] === true && $options[CURLOPT_SSL_VERIFYHOST] === 2 &&
        $options[CURLOPT_CONNECTTIMEOUT_MS] === 5000 && $options[CURLOPT_TIMEOUT_MS] === 30000,
        'certificate verification and bounded timeouts');
    $ok($options[CURLOPT_POST] === true && $options[CURLOPT_POSTFIELDS] === $body &&
        $options[CURLOPT_HTTPHEADER] === [
            'Content-Type: application/json', 'Accept: application/json',
            'Authorization: Bearer '.$key, 'X-Client-Request-Id: '.$requestId,
        ], 'exact POST headers and payload');

    Fixture::$status = 429;
    Fixture::$chunks = ['{"error":"fixture-only"}'];
    $before = Fixture::$attempts;
    $result = Transport::post($body, $key, $requestId);
    $ok($result['status'] === 429 && $result['body'] === Fixture::$chunks[0] &&
        Fixture::$attempts === $before + 1, 'rate limit returned once without retry');
    Fixture::$status = 302;
    Fixture::$headers = ["HTTP/2 302\r\n", "Location: https://fixture.invalid/\r\n"];
    $result = Transport::post($body, $key, $requestId);
    $ok($result['status'] === 302 && $result['requestId'] === null, 'redirect returned to caller without following');

    Fixture::$status = 200;
    Fixture::$headers = ["HTTP/1.1 100 Continue\r\n", "X-Request-Id: req_interim\r\n", "\r\n",
        "HTTP/2 200\r\n", "x-request-id: req_final\r\n", "\r\n"];
    Fixture::$chunks = [str_repeat('a', 16380), '1234'];
    $result = Transport::post($body, $key, $requestId);
    $ok(strlen($result['body']) === 16384 && $result['requestId'] === 'req_final',
        'exact response limit and final header metadata');
    Fixture::$chunks[] = 'x';
    $denied(static fn() => Transport::post($body, $key, $requestId), 'response over limit aborted');
    Fixture::$chunks = [str_repeat('x', 16385)];
    $denied(static fn() => Transport::post($body, $key, $requestId), 'single oversized chunk aborted');
    Fixture::$chunks = ['{}'];
    Fixture::$headers = [str_repeat('x', 16385)];
    $denied(static fn() => Transport::post($body, $key, $requestId), 'oversized headers aborted');
    Fixture::$headers = [str_repeat('x', 16380), '12345'];
    $denied(static fn() => Transport::post($body, $key, $requestId), 'cumulative header bound');
    Fixture::$headers = ["X-Request-Id: req_first\r\n", "X-Request-Id: req_second\r\n"];
    $denied(static fn() => Transport::post($body, $key, $requestId), 'ambiguous request ID aborted');
    Fixture::$headers = ["X-Request-Id: unsafe value\r\n"];
    $denied(static fn() => Transport::post($body, $key, $requestId), 'unsafe request ID aborted');
    Fixture::$headers = [];
    Fixture::$succeeds = false;
    $before = Fixture::$attempts;
    $denied(static fn() => Transport::post($body, $key, $requestId), 'network failure sanitized');
    $ok(Fixture::$attempts === $before + 1 && Fixture::$closed === Fixture::$created,
        'failed request never retries and closes its handle');
    Fixture::$succeeds = true;
    Fixture::$status = 0;
    $denied(static fn() => Transport::post($body, $key, $requestId), 'missing final HTTP status');
    $ok(Fixture::$closed === Fixture::$created, 'every handle closed after success or failure');

    echo 'ONEPAGE RESPONSES HTTP TRANSPORT PASS: '.$checks.' offline assertions; NETWORK SUBSTITUTED; NO API CALL.'."\n";
}
