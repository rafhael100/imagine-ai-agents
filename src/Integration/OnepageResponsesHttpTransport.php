<?php
declare(strict_types=1);

namespace Imagine\Agents\Integration;

use RuntimeException;
use stdClass;
use Throwable;

/**
 * One bounded HTTPS attempt. Authorization, persistence and reconciliation
 * belong to the caller; this transport never retries or reads credentials.
 */
final class OnepageResponsesHttpTransport
{
    private const ENDPOINT = 'https://api.openai.com/v1/responses';
    private const FAILED = 'ONEPAGE_PROVIDER_TRANSPORT_FAILED';
    private const MAX_REQUEST_BYTES = 4096;
    private const MAX_RESPONSE_BYTES = 16384;
    private const MAX_HEADER_BYTES = 16384;

    /** @return array{status: int, body: string, requestId: ?string} */
    public static function post(
        string $body,
        #[\SensitiveParameter] string $apiKey,
        string $clientRequestId,
    ): array {
        $handle = null;
        try {
            // Validate before creating a handle; never permit header injection.
            if ($body === '' || strlen($body) > self::MAX_REQUEST_BYTES ||
                !(json_decode($body, false, 16, JSON_THROW_ON_ERROR) instanceof stdClass) ||
                preg_match('/\A[\x21-\x7E]{1,1024}\z/D', $apiKey) !== 1 ||
                preg_match('/\Aonepage-[a-f0-9]{64}\z/D', $clientRequestId) !== 1 ||
                !extension_loaded('curl')) {
                throw new RuntimeException();
            }

            $responseBody = '';
            $headerBytes = 0;
            $requestId = null;
            $writeBody = static function ($unusedHandle, string $chunk) use (&$responseBody): int {
                $length = strlen($chunk);
                if ($length > self::MAX_RESPONSE_BYTES - strlen($responseBody)) return 0;
                $responseBody .= $chunk;
                return $length;
            };
            $readHeader = static function ($unusedHandle, string $line) use (
                &$headerBytes, &$requestId,
            ): int {
                $length = strlen($line);
                if ($length > self::MAX_HEADER_BYTES - $headerBytes) return 0;
                $headerBytes += $length;
                // A final response replaces metadata from 100 Continue or a
                // proxy CONNECT block. All blocks still share the size bound.
                if (preg_match('/\AHTTP\/\S+ [1-5][0-9]{2}(?:[ \r\n]|$)/D', $line) === 1) {
                    $requestId = null;
                    return $length;
                }
                $colon = strpos($line, ':');
                if ($colon !== false && strcasecmp(substr($line, 0, $colon), 'x-request-id') === 0) {
                    $value = trim(substr(rtrim($line, "\r\n"), $colon + 1), " \t");
                    if ($requestId !== null ||
                        preg_match('/\Areq_[A-Za-z0-9_-]{1,128}\z/D', $value) !== 1) {
                        return 0;
                    }
                    $requestId = $value;
                }
                return $length;
            };

            $handle = curl_init(self::ENDPOINT);
            if ($handle === false || !curl_setopt_array($handle, [
                CURLOPT_POST => true,
                CURLOPT_POSTFIELDS => $body,
                CURLOPT_HTTPHEADER => [
                    'Content-Type: application/json',
                    'Accept: application/json',
                    'Authorization: Bearer '.$apiKey,
                    'X-Client-Request-Id: '.$clientRequestId,
                ],
                CURLOPT_PROTOCOLS => CURLPROTO_HTTPS,
                CURLOPT_REDIR_PROTOCOLS => CURLPROTO_HTTPS,
                CURLOPT_FOLLOWLOCATION => false,
                CURLOPT_MAXREDIRS => 0,
                CURLOPT_SSL_VERIFYPEER => true,
                CURLOPT_SSL_VERIFYHOST => 2,
                CURLOPT_CONNECTTIMEOUT_MS => 5000,
                CURLOPT_TIMEOUT_MS => 30000,
                CURLOPT_RETURNTRANSFER => false,
                CURLOPT_HEADER => false,
                CURLOPT_WRITEFUNCTION => $writeBody,
                CURLOPT_HEADERFUNCTION => $readHeader,
            ])) {
                throw new RuntimeException();
            }

            // Exactly one attempt, including timeouts and non-success statuses.
            // A timeout does not establish whether the provider performed work.
            if (curl_exec($handle) !== true) throw new RuntimeException();
            $status = curl_getinfo($handle, CURLINFO_RESPONSE_CODE);
            if (!is_int($status) || $status < 200 || $status > 599) throw new RuntimeException();
            return ['status' => $status, 'body' => $responseBody, 'requestId' => $requestId];
        } catch (Throwable) {
            // No curl_error(), provider body, credential or previous exception.
            throw new RuntimeException(self::FAILED);
        } finally {
            if ($handle !== null && $handle !== false) curl_close($handle);
        }
    }
}
