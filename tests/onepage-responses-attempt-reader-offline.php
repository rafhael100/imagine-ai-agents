<?php
declare(strict_types=1);

require_once dirname(__DIR__).'/src/Integration/OnepageResponsesProcessWorker.php';
require_once dirname(__DIR__).'/src/Integration/OnepageResponsesAttemptReader.php';

use Imagine\Agents\Integration\OnepageCopyProcessWorker as Mock;
use Imagine\Agents\Integration\OnepageResponsesAttemptReader as Reader;
use Imagine\Agents\Integration\OnepageResponsesProcessWorker as Worker;
use Imagine\Agents\Integration\OnepageResponsesStructuredBoundary as Boundary;

$checks = 0;
$check = static function (bool $condition, string $message) use (&$checks): void {
    if (!$condition) throw new RuntimeException('OnePage attempt reader: '.$message);
    ++$checks;
};
$deny = static function (callable $call, string $expected, string $message) use ($check): void {
    $denied = false;
    ob_start();
    try { $call(); } catch (RuntimeException $error) {
        $denied = $error->getMessage() === $expected && $error->getPrevious() === null;
    } finally { $output = ob_get_clean(); }
    $check($denied && $output === '', $message);
};
$encode = static fn(mixed $value): string => json_encode($value,
    JSON_THROW_ON_ERROR | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
$task = [
    'schemaVersion' => 'sites.onepage-agent-task.v1',
    'taskRef' => 'task-'.str_repeat('a', 32),
    'correlationRef' => 'corr-'.str_repeat('b', 32),
    'agentVersion' => Mock::VERSION,
    'briefRevision' => 1,
    'briefSha256' => str_repeat('c', 64),
    'copyHints' => [
        'subject' => 'Serviços demonstrativos de manutenção de bicicletas',
        'audience' => 'Público inteiramente fictício',
        'tone' => 'Clareza e acessibilidade',
    ],
];
$taskJson = $encode($task);
$model = 'model-fixture-only';
$copy = json_decode(Mock::execute($taskJson), true, 8, JSON_THROW_ON_ERROR)['copy'];
$provider = [
    'id' => 'resp_fixture_readonly_001', 'model' => $model, 'status' => 'completed',
    'output' => [[
        'type' => 'message', 'role' => 'assistant', 'status' => 'completed',
        'content' => [[
            'type' => 'output_text', 'text' => $encode($copy), 'annotations' => [], 'logprobs' => [],
        ]],
    ]],
    'usage' => ['input_tokens' => 120, 'output_tokens' => 90, 'total_tokens' => 210],
];
$http = ['status' => 200, 'body' => $encode($provider), 'requestId' => 'req_fixture_readonly_001'];
$sendCalls = 0;
$send = static function () use (&$sendCalls, $http): array { ++$sendCalls; return $http; };

// Both /tmp and the cloud /workspace can have a world-writable ancestor.
// Keep this disposable service fixture beneath the executor's private home,
// without relaxing the reader's custody rules or changing global permissions.
$privateTestParent = getenv('HOME');
if (!is_string($privateTestParent) || !str_starts_with($privateTestParent, '/') || !is_dir($privateTestParent)) {
    throw new RuntimeException('A private test parent directory is required');
}
$directory = rtrim($privateTestParent, '/').'/.onepage-reader-test-'.bin2hex(random_bytes(10));
if (!mkdir($directory, 0700)) throw new RuntimeException('Could not create private reader fixture');
$newFile = static function (string $name) use ($directory): string {
    $path = $directory.'/'.$name.'.sqlite';
    if (!touch($path) || !chmod($path, 0600)) throw new RuntimeException('Could not create fixture ledger');
    return $path;
};
$connect = static function (string $path): PDO {
    $db = new PDO('sqlite:'.$path);
    $db->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);
    return $db;
};
$snapshot = static function (PDO $db, string $path): array {
    $schema = $db->query('SELECT type,name,tbl_name,sql FROM sqlite_master ORDER BY type,name')
        ->fetchAll(PDO::FETCH_ASSOC);
    $rows = $db->query('SELECT * FROM onepage_provider_runs ORDER BY task_ref')->fetchAll(PDO::FETCH_ASSOC);
    clearstatcache(true, $path);
    return ['fileSha256' => hash_file('sha256', $path), 'schema' => $schema, 'rows' => $rows];
};
$assertStatus = static function (array $status, string $state) use ($check, $task, $taskJson, $model): void {
    $keys = ['schemaVersion', 'workerVersion', 'state', 'taskRef', 'correlationRef',
        'taskSha256', 'model', 'requestSha256', 'clientRequestId', 'createdAt', 'updatedAt',
        'receiptAvailable', 'receiptSha256', 'reconciliationRequired', 'automaticRetryAllowed'];
    $check(count($status) === count($keys) && array_diff($keys, array_keys($status)) === [] &&
        $status['schemaVersion'] === 'sites.onepage-provider-attempt.v1' &&
        $status['workerVersion'] === Worker::VERSION && $status['state'] === $state,
        $state.' uses the closed metadata contract');
    $check($status['taskRef'] === $task['taskRef'] && $status['correlationRef'] === $task['correlationRef'] &&
        $status['taskSha256'] === hash('sha256', $taskJson) && $status['model'] === $model &&
        $status['requestSha256'] === hash('sha256', Boundary::request($taskJson, $model)) &&
        is_string($status['clientRequestId']) &&
        preg_match('/\Aonepage-[a-f0-9]{64}\z/D', $status['clientRequestId']) === 1,
        $state.' remains bound to the original task and prepared request');
    $pending = in_array($state, ['started', 'indeterminate'], true);
    $check($status['automaticRetryAllowed'] === false && $status['reconciliationRequired'] === $pending &&
        $status['receiptAvailable'] === ($state === 'completed') &&
        ($state === 'completed' ? is_string($status['receiptSha256']) : $status['receiptSha256'] === null),
        $state.' never grants another dispatch and reports receipt availability honestly');
    foreach (['createdAt', 'updatedAt'] as $field) {
        $empty = in_array($state, ['uninitialized', 'absent'], true);
        $check($empty ? $status[$field] === null :
            is_string($status[$field]) && preg_match('/\A\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\z/D', $status[$field]) === 1,
            $state.' has appropriate '.$field.' metadata');
    }
};

$absentDb = $completedDb = $pendingDb = $walDb = $badSchemaDb = null;
$absentWorker = $completedWorker = $pendingWorker = $walWorker = null;
try {
    $missing = $directory.'/does-not-exist.sqlite';
    $deny(static fn() => Reader::inspect($taskJson, $model, $missing), Reader::DENIED,
        'missing database is not silently provisioned');
    $check(!file_exists($missing), 'missing path remains absent after read refusal');

    $uninitialized = $newFile('uninitialized');
    $emptyDigest = hash_file('sha256', $uninitialized);
    $assertStatus(Reader::inspect($taskJson, $model, $uninitialized), 'uninitialized');
    $deny(static fn() => Reader::receipt($taskJson, $model, $uninitialized), Reader::NOT_FOUND,
        'uninitialized ledger has no invented receipt');
    clearstatcache(true, $uninitialized);
    $check(filesize($uninitialized) === 0 && hash_file('sha256', $uninitialized) === $emptyDigest,
        'reader leaves an empty file without SQLite schema initialization');

    $absentPath = $newFile('absent');
    $absentDb = $connect($absentPath); $absentWorker = new Worker($absentDb);
    $absentBefore = $snapshot($absentDb, $absentPath);
    $assertStatus(Reader::inspect($taskJson, $model, $absentPath), 'absent');
    $deny(static fn() => Reader::receipt($taskJson, $model, $absentPath), Reader::NOT_FOUND,
        'initialized ledger without task returns result-not-found');
    $check($snapshot($absentDb, $absentPath) === $absentBefore,
        'absent lookup neither claims the task nor changes schema or bytes');

    $completedPath = $newFile('completed');
    $completedDb = $connect($completedPath); $completedWorker = new Worker($completedDb);
    $receiptJson = $completedWorker->execute($taskJson, $model, $send);
    $receipt = json_decode($receiptJson, true, 16, JSON_THROW_ON_ERROR);
    $completedBefore = $snapshot($completedDb, $completedPath);
    $completedStatus = Reader::inspect($taskJson, $model, $completedPath);
    $assertStatus($completedStatus, 'completed');
    $check($completedStatus['receiptSha256'] === hash('sha256', $receiptJson) &&
        $completedStatus['clientRequestId'] === $receipt['provider']['clientRequestId'] &&
        !str_contains($encode($completedStatus), $copy['headline']) &&
        !array_key_exists('copy', $completedStatus), 'metadata exposes binding and digest without copy');
    $check(Reader::receipt($taskJson, $model, $completedPath) === $receiptJson && $sendCalls === 1,
        'completed lookup returns exact persisted bytes with no extra provider call');
    chmod($completedPath, 0400); clearstatcache(true, $completedPath);
    try {
        $check(Reader::receipt($taskJson, $model, $completedPath) === $receiptJson &&
            Reader::inspect($taskJson, $model, $completedPath) === $completedStatus,
            'read-only 0400 ledger supports both operations without write permission');
    } finally { chmod($completedPath, 0600); clearstatcache(true, $completedPath); }
    $check($snapshot($completedDb, $completedPath) === $completedBefore &&
        strtolower((string) $completedDb->query('PRAGMA journal_mode')->fetchColumn()) === 'delete',
        'completed reads preserve DELETE-mode file hash, rows and schema');

    $pendingPath = $newFile('pending');
    $pendingDb = $connect($pendingPath); $pendingWorker = new Worker($pendingDb);
    $pendingSends = 0;
    $startedRead = [];
    $pendingSend = static function () use (&$pendingSends, &$startedRead, $pendingDb,
        $pendingPath, $snapshot, $taskJson, $model): never {
        ++$pendingSends;
        $startedRead['before'] = $snapshot($pendingDb, $pendingPath);
        $startedRead['status'] = Reader::inspect($taskJson, $model, $pendingPath);
        try { Reader::receipt($taskJson, $model, $pendingPath); } catch (RuntimeException $error) {
            $startedRead['error'] = $error->getMessage();
            $startedRead['noPrevious'] = $error->getPrevious() === null;
        }
        $startedRead['after'] = $snapshot($pendingDb, $pendingPath);
        throw new RuntimeException('Fictional ambiguous provider timeout');
    };
    $deny(static fn() => $pendingWorker->execute($taskJson, $model, $pendingSend),
        Worker::RECONCILE, 'real worker records the simulated uncertain attempt');
    // Assert outside the deliberately failing callback: Worker sanitizes its
    // exceptions, so an assertion thrown inside it could otherwise be hidden.
    $check(isset($startedRead['status'], $startedRead['before'], $startedRead['after']),
        'in-flight observations completed before the simulated transport failure');
    $assertStatus($startedRead['status'], 'started');
    $check(($startedRead['error'] ?? null) === Reader::RECONCILE &&
        ($startedRead['noPrevious'] ?? false) === true,
        'in-flight attempt cannot produce a receipt or authorize a retry');
    $check($startedRead['after'] === $startedRead['before'],
        'reading started state never acquires or finishes the claim');
    $pendingBefore = $snapshot($pendingDb, $pendingPath);
    $assertStatus(Reader::inspect($taskJson, $model, $pendingPath), 'indeterminate');
    $deny(static fn() => Reader::receipt($taskJson, $model, $pendingPath), Reader::RECONCILE,
        'indeterminate attempt remains a reconciliation result');
    $check($snapshot($pendingDb, $pendingPath) === $pendingBefore && $pendingSends === 1,
        'uncertain lookup neither retries nor rewrites the failed attempt');

    $changedTask = $task; $changedTask['briefRevision'] = 2;
    $deny(static fn() => Reader::inspect($encode($changedTask), $model, $completedPath), Reader::DENIED,
        'same task reference cannot read a different briefing revision');
    $deny(static fn() => Reader::receipt($taskJson, 'other-fixture-model', $completedPath), Reader::DENIED,
        'same task cannot read a result for another requested model');
    $check($snapshot($completedDb, $completedPath) === $completedBefore,
        'conflicting reads leave the original successful run intact');

    $setReceipt = static function (string $json) use ($completedDb): void {
        $update = $completedDb->prepare('UPDATE onepage_provider_runs SET receipt_json=?,receipt_sha256=?');
        $update->execute([$json, hash('sha256', $json)]);
    };
    $wrongBinding = $receipt; $wrongBinding['briefRevision'] = 2;
    $wrongCopy = $receipt; $wrongCopy['copy']['headline'] = '<script>fictional</script>';
    $wrongCopy['copySha256'] = hash('sha256', $encode($wrongCopy['copy']));
    $duplicate = substr($receiptJson, 0, -1).',"taskRef":'.$encode($task['taskRef']).'}';
    foreach (['wrong-binding' => $encode($wrongBinding), 'html-with-new-digests' => $encode($wrongCopy),
        'duplicate-key' => $duplicate] as $case => $invalidJson) {
        $setReceipt($invalidJson);
        $corruptBefore = $snapshot($completedDb, $completedPath);
        $deny(static fn() => Reader::inspect($taskJson, $model, $completedPath), Reader::DENIED,
            'status rejects '.$case.' even with a recomputed storage digest');
        $deny(static fn() => Reader::receipt($taskJson, $model, $completedPath), Reader::DENIED,
            'receipt rejects '.$case.' even with a recomputed storage digest');
        $check($snapshot($completedDb, $completedPath) === $corruptBefore,
            'reader does not repair or replace '.$case.' state');
    }
    $setReceipt($receiptJson);
    $check(Reader::receipt($taskJson, $model, $completedPath) === $receiptJson,
        'restored original test receipt is readable after denied corruptions');

    chmod($completedPath, 0644); clearstatcache(true, $completedPath);
    try {
        $deny(static fn() => Reader::inspect($taskJson, $model, $completedPath), Reader::DENIED,
            'group/world-readable database is rejected');
    } finally { chmod($completedPath, 0600); clearstatcache(true, $completedPath); }
    $link = $directory.'/linked.sqlite';
    if (!symlink($completedPath, $link)) throw new RuntimeException('Could not prepare symlink fixture');
    $deny(static fn() => Reader::inspect($taskJson, $model, $link), Reader::DENIED,
        'database symlink cannot change the trusted file selection');
    unlink($link);
    chmod($directory, 0770); clearstatcache(true, $directory);
    try {
        $deny(static fn() => Reader::inspect($taskJson, $model, $completedPath), Reader::DENIED,
            'replaceable ancestor directory is rejected');
    } finally { chmod($directory, 0700); clearstatcache(true, $directory); }
    $badSchemaPath = $newFile('bad-schema');
    $badSchemaDb = $connect($badSchemaPath);
    $badSchemaDb->exec('CREATE TABLE onepage_provider_runs (task_ref TEXT)');
    $badSchemaBefore = hash_file('sha256', $badSchemaPath);
    $deny(static fn() => Reader::inspect($taskJson, $model, $badSchemaPath), Reader::DENIED,
        'incompatible existing schema is not treated as an absent task');
    $check(hash_file('sha256', $badSchemaPath) === $badSchemaBefore,
        'reader does not migrate an incompatible schema');

    // Keep the writer open and checkpoint the schema before dispatch. The new
    // completed receipt then exists only in WAL; immutable=1 would miss it.
    $walPath = $newFile('wal-result');
    $walDb = $connect($walPath);
    $check(strtolower((string) $walDb->query('PRAGMA journal_mode=WAL')->fetchColumn()) === 'wal',
        'WAL fixture uses an actual SQLite WAL journal');
    $walDb->exec('PRAGMA wal_autocheckpoint=0');
    $walWorker = new Worker($walDb);
    $walDb->query('PRAGMA wal_checkpoint(TRUNCATE)')->fetchAll();
    $mainBeforeDispatch = hash_file('sha256', $walPath);
    $walReceipt = $walWorker->execute($taskJson, $model, $send);
    clearstatcache(true, $walPath.'-wal');
    $check(is_file($walPath.'-wal') && filesize($walPath.'-wal') > 0 &&
        hash_file('sha256', $walPath) === $mainBeforeDispatch,
        'completed run is committed in WAL without updating the main database');
    $walBefore = hash_file('sha256', $walPath.'-wal');
    $check(Reader::receipt($taskJson, $model, $walPath) === $walReceipt &&
        Reader::inspect($taskJson, $model, $walPath)['state'] === 'completed',
        'read-only lookup sees the committed WAL receipt instead of a stale main file');
    $check(hash_file('sha256', $walPath) === $mainBeforeDispatch &&
        hash_file('sha256', $walPath.'-wal') === $walBefore,
        'WAL lookup neither checkpoints nor mutates durable journal bytes');

    // CLI uses only MODEL and DB. No activation flag, API key or inherited
    // provider environment is passed. A trusted PHP wrapper is test-only.
    $configuredPhp = getenv('IMAGINE_TEST_PHP_EXECUTABLE');
    $php = is_string($configuredPhp) && $configuredPhp !== '' ? $configuredPhp : PHP_BINARY;
    $runCli = static function (array $arguments, string $path) use ($php, $model, $taskJson): array {
        $process = proc_open([$php, dirname(__DIR__).'/tools/onepage_responses_read_result.php', ...$arguments],
            [0 => ['pipe', 'r'], 1 => ['pipe', 'w'], 2 => ['pipe', 'w']], $pipes, null, [
                'IMAGINE_ONEPAGE_PROVIDER_MODEL' => $model,
                'IMAGINE_ONEPAGE_PROVIDER_DB' => $path,
            ]);
        if (!is_resource($process)) throw new RuntimeException('Could not launch read-only CLI');
        $exit = null; $stdout = ''; $stderr = '';
        try {
            @fwrite($pipes[0], $taskJson); fclose($pipes[0]);
            stream_set_blocking($pipes[1], false); stream_set_blocking($pipes[2], false);
            $deadline = hrtime(true) + 5000000000;
            while (true) {
                $stdout .= stream_get_contents($pipes[1], 8193 - strlen($stdout));
                $stderr .= stream_get_contents($pipes[2], 257 - strlen($stderr));
                if (strlen($stdout) > 8192 || strlen($stderr) > 256 || hrtime(true) > $deadline) {
                    throw new RuntimeException('Read-only CLI exceeded its bounded contract');
                }
                $status = proc_get_status($process);
                if (!$status['running']) {
                    $exit = $status['exitcode'];
                    $stdout .= stream_get_contents($pipes[1], 8193 - strlen($stdout));
                    $stderr .= stream_get_contents($pipes[2], 257 - strlen($stderr));
                    break;
                }
                usleep(10000);
            }
            if (strlen($stdout) > 8192 || strlen($stderr) > 256) throw new RuntimeException();
            return [$exit, $stdout, $stderr];
        } finally {
            if ($exit === null) proc_terminate($process, 9);
            foreach ($pipes as $pipe) if (is_resource($pipe)) fclose($pipe);
            proc_close($process);
        }
    };
    $beforeCli = $snapshot($completedDb, $completedPath);
    [$exit, $stdout, $stderr] = $runCli([], $completedPath);
    $check($exit === 0 && $stderr === '' && json_decode($stdout, true, 16, JSON_THROW_ON_ERROR) === $completedStatus,
        'real CLI defaults to metadata status using only model and database');
    [$exit, $stdout, $stderr] = $runCli(['receipt'], $completedPath);
    $check($exit === 0 && $stderr === '' && $stdout === $receiptJson,
        'real receipt CLI returns exact stored bytes without a credential');
    [$exit, $stdout, $stderr] = $runCli(['receipt'], $pendingPath);
    $check($exit === 2 && $stdout === '' && $stderr === Reader::RECONCILE."\n",
        'real CLI reports uncertain outcome with canonical exit 2');
    [$exit, $stdout, $stderr] = $runCli(['receipt'], $absentPath);
    $check($exit === 3 && $stdout === '' && $stderr === Reader::NOT_FOUND."\n",
        'real CLI reports missing receipt with canonical exit 3');
    [$exit, $stdout, $stderr] = $runCli(['retry'], $completedPath);
    $check($exit === 1 && $stdout === '' && $stderr === Reader::DENIED."\n",
        'real CLI exposes no retry command and returns only a canonical denial');
    $check($snapshot($completedDb, $completedPath) === $beforeCli &&
        $snapshot($pendingDb, $pendingPath) === $pendingBefore &&
        $snapshot($absentDb, $absentPath) === $absentBefore && $pendingSends === 1 && $sendCalls === 2,
        'all CLI operations preserve ledger files, states and original fictional dispatch counts');
} finally {
    $absentWorker = $completedWorker = $pendingWorker = $walWorker = null;
    $setReceipt = $pendingSend = null;
    $absentDb = $completedDb = $pendingDb = $walDb = $badSchemaDb = null;
    chmod($directory, 0700);
    foreach (glob($directory.'/*') ?: [] as $file) unlink($file);
    rmdir($directory);
}

echo 'ONEPAGE ATTEMPT READER PASS: '.$checks.
    ' checks; read-only SQLite + committed WAL + CLI recovery; SIMULATED PROVIDER; NO API CALL.'."\n";
