<?php
declare(strict_types=1);

require_once dirname(__DIR__).'/src/Integration/OnepageResponsesProcessWorker.php';

use Imagine\Agents\Integration\OnepageCopyProcessWorker as Mock;
use Imagine\Agents\Integration\OnepageResponsesProcessWorker as Worker;

$checks = 0;
$ok = static function (bool $condition, string $name) use (&$checks): void {
    if (!$condition) throw new RuntimeException('Provider worker test: '.$name);
    ++$checks;
};
$deny = static function (callable $call, string $code, string $name) use ($ok): void {
    try { $call(); } catch (RuntimeException $error) {
        $ok($error->getMessage() === $code && $error->getPrevious() === null, $name);
        return;
    }
    throw new RuntimeException('Unexpected acceptance: '.$name);
};
$encode = static fn(mixed $data): string => json_encode($data,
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
$response = [
    'id' => 'resp_'.str_repeat('d', 24), 'object' => 'response',
    'model' => $model, 'status' => 'completed', 'error' => null,
    'incomplete_details' => null, 'tools' => [],
    'output' => [[
        'type' => 'message', 'role' => 'assistant', 'status' => 'completed',
        'content' => [[
            'type' => 'output_text', 'text' => json_encode($copy, JSON_THROW_ON_ERROR | JSON_PRETTY_PRINT),
            'annotations' => [], 'logprobs' => [],
        ]],
    ]],
    'usage' => ['input_tokens' => 120, 'output_tokens' => 90, 'total_tokens' => 210],
];
$http = ['status' => 200, 'body' => $encode($response), 'requestId' => 'req_fixture_123'];
$directory = sys_get_temp_dir().'/imagine-onepage-provider-'.bin2hex(random_bytes(10));
if (!mkdir($directory, 0700)) throw new RuntimeException('Could not prepare private test state');
$connect = static function (string $name) use ($directory): PDO {
    $path = $directory.'/'.$name.'.sqlite';
    if (!is_file($path)) { touch($path); chmod($path, 0600); }
    return new PDO('sqlite:'.$path);
};
$noSend = static function (): never {
    throw new LogicException('The transport must not be invoked');
};

try {
    $db = $connect('success');
    $worker = new Worker($db);
    $calls = 0;
    $receiptJson = $worker->execute($taskJson, $model,
        static function (string $body, string $requestId) use (&$calls, $http, $db, $ok, $model): array {
            ++$calls;
            $row = $db->query('SELECT * FROM onepage_provider_runs')->fetch();
            $request = json_decode($body, true, 16, JSON_THROW_ON_ERROR);
            $ok($row['status'] === 'started' && $row['receipt_json'] === null,
                'durable started row exists before dispatch');
            $ok($row['request_sha256'] === hash('sha256', $body) &&
                $row['client_request_id'] === $requestId, 'persisted exact outbound identity');
            $ok($request['model'] === $model && $request['max_output_tokens'] === 700 &&
                $request['store'] === false, 'bounded explicit request');
            return $http;
        });
    $receipt = json_decode($receiptJson, true, 16, JSON_THROW_ON_ERROR);
    $ok($calls === 1, 'single dispatch for success');
    $ok($receipt['schemaVersion'] === 'sites.onepage-provider-response.v1' &&
        $receipt['workerVersion'] === Worker::VERSION &&
        $receipt['taskAgentVersion'] === Mock::VERSION, 'new receipt does not impersonate old mock protocol');
    $ok($receipt['taskRef'] === $task['taskRef'] &&
        $receipt['correlationRef'] === $task['correlationRef'] &&
        $receipt['taskSha256'] === hash('sha256', $taskJson) &&
        $receipt['briefRevision'] === 1 && $receipt['briefSha256'] === $task['briefSha256'],
        'receipt binds exact task and briefing revision');
    $ok($receipt['copy'] === $copy && $receipt['copySha256'] === hash('sha256', $encode($copy)),
        'copy normalized only after validation');
    $ok($receipt['provider']['responseRef'] === $response['id'] &&
        $receipt['provider']['requestId'] === 'req_fixture_123' &&
        $receipt['provider']['inputTokens'] === 120 && $receipt['provider']['outputTokens'] === 90,
        'only validated provider metadata and measured usage');
    $ok(!isset($receipt['canPublish'], $receipt['paymentApproved'], $receipt['clientAccepted']),
        'no new business authority');

    $restored = new Worker($connect('success'));
    $ok($restored->execute($taskJson, $model, $noSend) === $receiptJson,
        'reopened database returns same receipt without calling provider');
    foreach ([['briefRevision', 2], ['briefSha256', str_repeat('e', 64)],
        ['correlationRef', 'corr-'.str_repeat('f', 32)]] as [$field, $value]) {
        $changed = $task; $changed[$field] = $value;
        $deny(static fn() => $restored->execute($encode($changed), $model, $noSend),
            Worker::DENIED, 'same task cannot change '.$field);
    }
    $deny(static fn() => $restored->execute($taskJson, 'different-fixture-model', $noSend),
        Worker::DENIED, 'same task cannot silently switch models');
    $ok((int) $db->query('SELECT count(*) FROM onepage_provider_runs')->fetchColumn() === 1,
        'conflicts do not replace the recorded run');
    $db->exec("UPDATE onepage_provider_runs SET receipt_json='{}'");
    $deny(static fn() => $restored->execute($taskJson, $model, $noSend), Worker::DENIED,
        'corrupt cached receipt is never returned or regenerated');
    foreach ([['correlationRef', 'corr-'.str_repeat('e', 32)], ['briefRevision', 2],
        ['briefSha256', str_repeat('f', 64)], ['taskAgentVersion', 'other-worker'],
        ['executionMode', 'fabricated'], ['copySha256', str_repeat('0', 64)]] as [$field, $value]) {
        $changedReceipt = $receipt; $changedReceipt[$field] = $value;
        $changedJson = $encode($changedReceipt);
        $update = $db->prepare('UPDATE onepage_provider_runs SET receipt_json=?, receipt_sha256=?');
        $update->execute([$changedJson, hash('sha256', $changedJson)]);
        $deny(static fn() => $restored->execute($taskJson, $model, $noSend), Worker::DENIED,
            'cached '.$field.' remains bound even if storage checksum was recalculated');
    }

    foreach ([['callToAction', str_repeat('a', 81)], ['headline', 'Veja https://example.test']] as [$field, $value]) {
        $legacyReceipt=$receipt; $legacyReceipt['copy'][$field]=$value;
        $legacyReceipt['copySha256']=hash('sha256',$encode($legacyReceipt['copy']));
        $legacyJson=$encode($legacyReceipt);
        $update=$db->prepare('UPDATE onepage_provider_runs SET receipt_json=?, receipt_sha256=?');
        $update->execute([$legacyJson,hash('sha256',$legacyJson)]);
        $deny(static fn() => $restored->execute($taskJson,$model,$noSend), Worker::DENIED,
            'historical copy outside current Sites contract is rejected without re-execution');
    }

    $warnings=[];
    set_error_handler(static function (int $severity, string $message) use (&$warnings): bool {
        $warnings[]=$message;
        return true;
    });
    try {
        foreach (['name','missing-request-id','missing-tokens','extra-receipt','extra-provider'] as $case) {
            $inconsistent=$receipt;
            if ($case==='name') $inconsistent['provider']['name']='unexpected-provider';
            if ($case==='missing-request-id') unset($inconsistent['provider']['requestId']);
            if ($case==='missing-tokens') unset($inconsistent['provider']['inputTokens']);
            if ($case==='extra-receipt') $inconsistent['canPublish']=true;
            if ($case==='extra-provider') $inconsistent['provider']['unexpected']='value';
            $invalidJson=$encode($inconsistent);
            $update=$db->prepare('UPDATE onepage_provider_runs SET receipt_json=?, receipt_sha256=?');
            $update->execute([$invalidJson,hash('sha256',$invalidJson)]);
            $deny(static fn() => $restored->execute($taskJson,$model,$noSend), Worker::DENIED,
                'cached receipt shape remains compatible with strict consumer: '.$case);
        }
    } finally { restore_error_handler(); }
    $ok($warnings===[], 'incomplete stored provider data emits no PHP diagnostics');

    // Independent connections overlap while the first request is in flight.
    $first = new Worker($connect('concurrent'));
    $second = new Worker($connect('concurrent'));
    $overlapCalls = 0;
    $concurrentReceipt = $first->execute($taskJson, $model,
        static function () use ($second, $taskJson, $model, $noSend, $http, $deny, &$overlapCalls): array {
            ++$overlapCalls;
            $deny(static fn() => $second->execute($taskJson, $model, $noSend),
                Worker::RECONCILE, 'overlapping connection cannot dispatch a second request');
            return $http;
        });
    $ok($overlapCalls === 1 && $second->execute($taskJson, $model, $noSend) === $concurrentReceipt,
        'competing connection can read the completed result later');

    foreach (['timeout', 'http429', 'refusal', 'bad-request-id'] as $case) {
        $caseDb = $connect($case);
        $caseWorker = new Worker($caseDb);
        $caseCalls = 0;
        $send = static function () use ($case, &$caseCalls, $http): array {
            ++$caseCalls;
            if ($case === 'timeout') throw new RuntimeException('raw sensitive provider diagnostic');
            $result = $http;
            if ($case === 'http429') $result['status'] = 429;
            if ($case === 'refusal') $result['body'] = '{"status":"incomplete"}';
            if ($case === 'bad-request-id') $result['requestId'] = "req_bad\r\nInjected";
            return $result;
        };
        $deny(static fn() => $caseWorker->execute($taskJson, $model, $send), Worker::RECONCILE,
            $case.' is terminal pending reconciliation');
        $reopened = new Worker($connect($case));
        $deny(static fn() => $reopened->execute($taskJson, $model, $noSend), Worker::RECONCILE,
            $case.' cannot retry after process restart');
        $row = $caseDb->query('SELECT * FROM onepage_provider_runs')->fetch();
        $ok($caseCalls === 1 && $row['status'] === 'indeterminate' && $row['receipt_json'] === null &&
            $row['error_code'] === Worker::RECONCILE &&
            !str_contains($encode($row), 'raw sensitive'), $case.' stores sanitized state only');
    }

    $crashDb = $connect('crash');
    $crashWorker = new Worker($crashDb);
    $deny(static fn() => $crashWorker->execute($taskJson, $model,
        static function (): never { throw new RuntimeException('crash simulation'); }),
        Worker::RECONCILE, 'simulated interruption records attempt');
    $crashDb->exec("UPDATE onepage_provider_runs SET status='started', error_code=NULL");
    $deny(static fn() => (new Worker($connect('crash')))->execute($taskJson, $model, $noSend),
        Worker::RECONCILE, 'orphan started row blocks retry even without failure update');

    $invalidDb = $connect('invalid');
    $invalidWorker = new Worker($invalidDb);
    $invalid = $task; $invalid['copyHints']['subject'] = 'Real customer briefing is not authorized here';
    $deny(static fn() => $invalidWorker->execute($encode($invalid), $model, $noSend),
        Worker::DENIED, 'real briefing rejected before claim and transport');
    $deny(static fn() => $invalidWorker->execute($taskJson, '', $noSend), Worker::DENIED,
        'missing explicit model rejected before claim');
    $ok((int) $invalidDb->query('SELECT count(*) FROM onepage_provider_runs')->fetchColumn() === 0,
        'invalid requests do not occupy ledger entries');
    $deny(static fn() => new Worker(new PDO('sqlite::memory:')), Worker::DENIED,
        'non-durable database rejected');

    // Separate-process checks only use disabled/invalid configurations and '{}'.
    // No valid task is ever passed to the production executable in these tests.
    $environment = ['IMAGINE_ONEPAGE_PROVIDER_ENABLED' => '0'];
    foreach (['PHPRC', 'PHP_INI_SCAN_DIR', 'LD_LIBRARY_PATH'] as $name) {
        $value = getenv($name);
        if (is_string($value)) $environment[$name] = $value;
    }
    $runCli = static function (array $overrides) use ($environment): array {
        $pipes = [];
        $process = proc_open([PHP_BINARY, dirname(__DIR__).'/tools/onepage_responses_process_worker.php'],
            [0 => ['pipe', 'r'], 1 => ['pipe', 'w'], 2 => ['pipe', 'w']], $pipes, null,
            array_merge($environment, $overrides));
        if (!is_resource($process)) throw new RuntimeException('Could not run CLI');
        fwrite($pipes[0], '{}'); fclose($pipes[0]);
        $stdout = stream_get_contents($pipes[1]); fclose($pipes[1]);
        $stderr = stream_get_contents($pipes[2]); fclose($pipes[2]);
        return [proc_close($process), $stdout, $stderr];
    };
    [$exit, $stdout, $stderr] = $runCli([]);
    $ok($exit === 1 && $stdout === '' && $stderr === "ONEPAGE_PROVIDER_DISABLED\n",
        'separate executable is disabled by default with empty stdout');
    $cliPath = $directory.'/cli.sqlite'; touch($cliPath); chmod($cliPath, 0600);
    $config = [
        'IMAGINE_ONEPAGE_PROVIDER_ENABLED' => '1',
        'IMAGINE_ONEPAGE_PROVIDER_MODEL' => $model,
        'IMAGINE_ONEPAGE_PROVIDER_DB' => $cliPath,
        'IMAGINE_ONEPAGE_PROVIDER_API_KEY' => "fixture-invalid\nheader",
    ];
    [$exit, $stdout, $stderr] = $runCli($config);
    clearstatcache(true, $cliPath);
    $ok($exit === 1 && $stdout === '' && $stderr === "ONEPAGE_PROVIDER_DENIED\n" &&
        filesize($cliPath) === 0, 'invalid credential format cannot reserve a run or open database');
    $config['IMAGINE_ONEPAGE_PROVIDER_API_KEY'] = 'fixture-not-a-real-credential';
    chmod($cliPath, 0644);
    [$exit, $stdout, $stderr] = $runCli($config);
    clearstatcache(true, $cliPath);
    $ok($exit === 1 && $stdout === '' && $stderr === "ONEPAGE_PROVIDER_DENIED\n" &&
        filesize($cliPath) === 0, 'readable ledger rejected before database access');
    chmod($cliPath, 0600); chmod($directory, 0777);
    [$exit, $stdout, $stderr] = $runCli($config);
    clearstatcache(true, $cliPath);
    $ok($exit === 1 && $stdout === '' && $stderr === "ONEPAGE_PROVIDER_DENIED\n" &&
        filesize($cliPath) === 0, 'replaceable ledger directory rejected before database access');
    chmod($directory, 0700);
} finally {
    foreach (glob($directory.'/*') ?: [] as $file) unlink($file);
    rmdir($directory);
}

echo 'ONEPAGE PROVIDER WORKER PASS: '.$checks.
    ' offline assertions; durable SQLite; simulated transport; NO API CALL.'."\n";
