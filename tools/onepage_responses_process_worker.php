<?php
declare(strict_types=1);

// Separate executable: the existing mock executable and response stay unchanged.
// Only the trusted service environment configures enablement, model, key and ledger.
ini_set('display_errors', '0');
ini_set('log_errors', '0');
if (PHP_SAPI !== 'cli' || getenv('IMAGINE_ONEPAGE_PROVIDER_ENABLED') !== '1') {
    fwrite(STDERR, "ONEPAGE_PROVIDER_DISABLED\n");
    exit(1);
}

require_once dirname(__DIR__).'/src/Integration/OnepageResponsesProcessWorker.php';
require_once dirname(__DIR__).'/src/Integration/OnepageResponsesHttpTransport.php';

use Imagine\Agents\Integration\OnepageResponsesProcessWorker as Worker;
use Imagine\Agents\Integration\OnepageResponsesHttpTransport as Transport;

try {
    $model = getenv('IMAGINE_ONEPAGE_PROVIDER_MODEL');
    $database = getenv('IMAGINE_ONEPAGE_PROVIDER_DB');
    $key = getenv('IMAGINE_ONEPAGE_PROVIDER_API_KEY');
    if (!is_string($model) || $model === '' || !is_string($key) ||
        preg_match('/\A[\x21-\x7E]{1,1024}\z/D', $key) !== 1 ||
        !is_string($database) || !str_starts_with($database, '/') ||
        str_contains($database, "\0") || is_link($database) ||
        !is_file($database) || !is_readable($database) || !is_writable($database) ||
        !extension_loaded('mbstring') || !extension_loaded('pdo_sqlite') ||
        !extension_loaded('curl')) {
        throw new RuntimeException(Worker::DENIED);
    }
    // The service owner must provision a private, persistent, dedicated file.
    // Refuse group/world-readable state instead of silently creating a shared file.
    $permissions = fileperms($database);
    if ($permissions === false || ($permissions & 0077) !== 0) {
        throw new RuntimeException(Worker::DENIED);
    }
    // Any writable ancestor could let a different local user replace the
    // database and erase the claim. Provision this under the service directory.
    $parent = dirname($database);
    while (true) {
        $mode = fileperms($parent);
        if ($mode === false || is_link($parent) || ($mode & 0022) !== 0) {
            throw new RuntimeException(Worker::DENIED);
        }
        if ($parent === '/') break;
        $parent = dirname($parent);
    }
    $input = stream_get_contents(STDIN, 2049);
    if (!is_string($input) || $input === '' || strlen($input) > 2048) {
        throw new RuntimeException(Worker::DENIED);
    }
    umask(0077);
    $db = new PDO('sqlite:'.$database);
    $worker = new Worker($db);
    $output = $worker->execute($input, $model,
        static fn(string $body, string $requestId): array => Transport::post($body, $key, $requestId));
    fwrite(STDOUT, $output);
} catch (Throwable $error) {
    $code = $error->getMessage() === Worker::RECONCILE ? Worker::RECONCILE : Worker::DENIED;
    fwrite(STDERR, $code."\n");
    exit($code === Worker::RECONCILE ? 2 : 1);
}
