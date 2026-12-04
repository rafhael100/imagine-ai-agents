<?php
declare(strict_types=1);

// Read-only entry point. It never reads enablement/credentials or loads HTTP.
ini_set('display_errors', '0');
ini_set('log_errors', '0');
if (PHP_SAPI !== 'cli') {
    http_response_code(404);
    exit(1);
}

use Imagine\Agents\Integration\OnepageResponsesAttemptReader as Reader;

try {
    if ($argc < 1 || $argc > 2 || ($argc === 2 && !in_array($argv[1], ['status', 'receipt'], true))) {
        throw new RuntimeException();
    }
    $mode = $argv[1] ?? 'status';
    $model = getenv('IMAGINE_ONEPAGE_PROVIDER_MODEL');
    $database = getenv('IMAGINE_ONEPAGE_PROVIDER_DB');
    if (!is_string($model) || !is_string($database)) throw new RuntimeException();
    $taskJson = stream_get_contents(STDIN, 2049);
    if (!is_string($taskJson) || $taskJson === '' || strlen($taskJson) > 2048) throw new RuntimeException();
    require_once dirname(__DIR__).'/src/Integration/OnepageResponsesAttemptReader.php';
    $output = $mode === 'receipt'
        ? Reader::receipt($taskJson, $model, $database)
        : json_encode(Reader::inspect($taskJson, $model, $database),
            JSON_THROW_ON_ERROR | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES)."\n";
    $offset = 0;
    while ($offset < strlen($output)) {
        $written = fwrite(STDOUT, substr($output, $offset));
        if ($written === false || $written === 0) throw new RuntimeException();
        $offset += $written;
    }
} catch (Throwable $error) {
    $codes = [
        'ONEPAGE_PROVIDER_RECONCILIATION_REQUIRED' => 2,
        'ONEPAGE_PROVIDER_RESULT_NOT_FOUND' => 3,
    ];
    $code = array_key_exists($error->getMessage(), $codes)
        ? $error->getMessage() : 'ONEPAGE_PROVIDER_READ_DENIED';
    fwrite(STDERR, $code."\n");
    exit($codes[$code] ?? 1);
}
