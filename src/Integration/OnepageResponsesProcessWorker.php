<?php
declare(strict_types=1);

namespace Imagine\Agents\Integration;

use PDO;
use RuntimeException;
use Throwable;

require_once __DIR__.'/OnepageCopyProcessWorker.php';
require_once __DIR__.'/OnepageResponsesStructuredBoundary.php';

/**
 * A durable, single-attempt provider rehearsal for the existing fictional task.
 * The authenticated host owns admission, the model, credential and database.
 * This worker has no Portal identity, payment, approval or publishing powers.
 */
final class OnepageResponsesProcessWorker
{
    public const VERSION = 'imagine.onepage-responses-worker.v1';
    public const DENIED = 'ONEPAGE_PROVIDER_DENIED';
    public const RECONCILE = 'ONEPAGE_PROVIDER_RECONCILIATION_REQUIRED';

    public function __construct(private readonly PDO $db)
    {
        try {
            if ($db->getAttribute(PDO::ATTR_DRIVER_NAME) !== 'sqlite') {
                throw new RuntimeException();
            }
            $db->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);
            $db->setAttribute(PDO::ATTR_DEFAULT_FETCH_MODE, PDO::FETCH_ASSOC);
            $databases = $db->query('PRAGMA database_list')->fetchAll();
            $main = array_values(array_filter($databases,
                static fn(array $database): bool => $database['name'] === 'main'));
            // In-memory storage cannot prevent another process from sending again.
            if (count($main) !== 1 || $main[0]['file'] === '') throw new RuntimeException();
            $db->exec('PRAGMA busy_timeout = 5000');
            $db->exec('PRAGMA synchronous = FULL');
            $mode = strtolower((string) $db->query('PRAGMA journal_mode')->fetchColumn());
            if (!in_array($mode, ['delete', 'truncate', 'persist', 'wal'], true)) {
                throw new RuntimeException();
            }
            $db->exec("CREATE TABLE IF NOT EXISTS onepage_provider_runs (
                task_ref TEXT PRIMARY KEY NOT NULL,
                task_sha256 TEXT NOT NULL,
                model TEXT NOT NULL,
                request_sha256 TEXT NOT NULL,
                client_request_id TEXT NOT NULL UNIQUE,
                status TEXT NOT NULL CHECK (status IN ('started','completed','indeterminate')),
                receipt_json TEXT,
                receipt_sha256 TEXT,
                error_code TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )");
        } catch (Throwable) {
            throw new RuntimeException(self::DENIED);
        }
    }

    /**
     * @param callable(string,string):array{status:int,body:string,requestId:?string} $send
     * The production caller supplies the fixed HTTPS transport, not task input.
     */
    public function execute(string $taskJson, string $model, callable $send): string
    {
        try {
            $body = OnepageResponsesStructuredBoundary::request($taskJson, $model);
            $task = json_decode($taskJson, true, 8, JSON_THROW_ON_ERROR);
            $taskHash = hash('sha256', $taskJson);
            $requestHash = hash('sha256', $body);
            // A trace identifier, not a promise of provider-side deduplication.
            $clientRequestId = 'onepage-'.hash('sha256',
                self::VERSION."\n".$task['taskRef']."\n".$taskHash."\n".$model."\n".$requestHash);
        } catch (Throwable) {
            throw new RuntimeException(self::DENIED);
        }

        $cached = $this->claim($task, $taskHash, $model, $requestHash, $clientRequestId);
        if ($cached !== null) return $cached;

        // The started row is committed before this point. A crash from now on
        // must never result in an automatic retry, even if no response was saved.
        try {
            $http = $send($body, $clientRequestId);
            if (!is_array($http) || ($http['status'] ?? null) !== 200 ||
                !isset($http['body']) || !is_string($http['body']) ||
                !array_key_exists('requestId', $http) ||
                ($http['requestId'] !== null &&
                    (!is_string($http['requestId']) ||
                     preg_match('/\Areq_[A-Za-z0-9_-]{1,128}\z/D', $http['requestId']) !== 1))) {
                throw new RuntimeException();
            }
            $accepted = OnepageResponsesStructuredBoundary::accept($taskJson, $http['body'], $model);
            $receipt = [
                'schemaVersion' => 'sites.onepage-provider-response.v1',
                'workerVersion' => self::VERSION,
                'executionMode' => 'provider-response',
                'taskRef' => $accepted['taskRef'],
                'correlationRef' => $accepted['correlationRef'],
                'taskAgentVersion' => $accepted['agentVersion'],
                'taskSha256' => $taskHash,
                'briefRevision' => $accepted['briefRevision'],
                'briefSha256' => $accepted['briefSha256'],
                'copy' => json_decode($accepted['acceptedCopyJson'], true, 8, JSON_THROW_ON_ERROR),
                'copySha256' => $accepted['acceptedCopySha256'],
                'provider' => [
                    'name' => 'openai-responses',
                    'model' => $model,
                    'responseRef' => $accepted['providerResponseRef'],
                    'requestId' => $http['requestId'],
                    'clientRequestId' => $clientRequestId,
                    'requestSha256' => $requestHash,
                    'inputTokens' => $accepted['inputTokens'],
                    'outputTokens' => $accepted['outputTokens'],
                ],
            ];
            $json = json_encode($receipt, JSON_THROW_ON_ERROR |
                JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
            if (strlen($json) > 8192) throw new RuntimeException();
            $update = $this->db->prepare("UPDATE onepage_provider_runs SET
                status='completed', receipt_json=:receipt, receipt_sha256=:digest,
                updated_at=CURRENT_TIMESTAMP
                WHERE task_ref=:task AND task_sha256=:hash AND status='started'");
            $update->execute([
                'receipt' => $json, 'digest' => hash('sha256', $json),
                'task' => $task['taskRef'], 'hash' => $taskHash,
            ]);
            if ($update->rowCount() !== 1) throw new RuntimeException();
            return $json;
        } catch (Throwable) {
            // Do not retain provider bodies, exceptions, prompts or credentials.
            // If this update itself fails, the durable started row still blocks retry.
            try {
                $update = $this->db->prepare("UPDATE onepage_provider_runs SET
                    status='indeterminate', error_code=:error, updated_at=CURRENT_TIMESTAMP
                    WHERE task_ref=:task AND task_sha256=:hash AND status='started'");
                $update->execute([
                    'error' => self::RECONCILE, 'task' => $task['taskRef'], 'hash' => $taskHash,
                ]);
            } catch (Throwable) {
                // An unavailable ledger cannot authorize a second network attempt.
            }
            throw new RuntimeException(self::RECONCILE);
        }
    }

    private function claim(
        array $task,
        string $taskHash,
        string $model,
        string $requestHash,
        string $clientRequestId,
    ): ?string {
        $taskRef = $task['taskRef'];
        $transaction = false;
        try {
            $this->db->exec('BEGIN IMMEDIATE');
            $transaction = true;
            $query = $this->db->prepare('SELECT * FROM onepage_provider_runs WHERE task_ref=:task');
            $query->execute(['task' => $taskRef]);
            $row = $query->fetch();
            if ($row !== false) {
                if ($row['task_sha256'] !== $taskHash || $row['model'] !== $model ||
                    $row['request_sha256'] !== $requestHash ||
                    $row['client_request_id'] !== $clientRequestId) {
                    throw new RuntimeException(self::DENIED);
                }
                if ($row['status'] !== 'completed') throw new RuntimeException(self::RECONCILE);
                $receipt = $this->cachedReceipt($row, $task, $taskHash, $model,
                    $requestHash, $clientRequestId);
                $this->db->exec('COMMIT');
                $transaction = false;
                return $receipt;
            }
            $insert = $this->db->prepare("INSERT INTO onepage_provider_runs
                (task_ref, task_sha256, model, request_sha256, client_request_id, status)
                VALUES (:task, :hash, :model, :request, :client, 'started')");
            $insert->execute([
                'task' => $taskRef, 'hash' => $taskHash, 'model' => $model,
                'request' => $requestHash, 'client' => $clientRequestId,
            ]);
            $this->db->exec('COMMIT');
            $transaction = false;
            return null;
        } catch (Throwable $error) {
            if ($transaction) {
                try { $this->db->exec('ROLLBACK'); } catch (Throwable) {}
            }
            throw new RuntimeException($error->getMessage() === self::RECONCILE
                ? self::RECONCILE : self::DENIED);
        }
    }

    private function cachedReceipt(
        array $row,
        array $task,
        string $taskHash,
        string $model,
        string $requestHash,
        string $clientRequestId,
    ): string {
        $json = $row['receipt_json'];
        if (!is_string($json) || $json === '' || strlen($json) > 8192 ||
            !is_string($row['receipt_sha256']) ||
            !hash_equals($row['receipt_sha256'], hash('sha256', $json))) {
            throw new RuntimeException(self::DENIED);
        }
        OnepageJson::decode($json);
        $receipt = json_decode($json, true, 16, JSON_THROW_ON_ERROR);
        $receiptKeys = ['schemaVersion', 'workerVersion', 'executionMode', 'taskRef',
            'correlationRef', 'taskAgentVersion', 'taskSha256', 'briefRevision',
            'briefSha256', 'copy', 'copySha256', 'provider'];
        $providerKeys = ['name', 'model', 'responseRef', 'requestId', 'clientRequestId',
            'requestSha256', 'inputTokens', 'outputTokens'];
        $provider = $receipt['provider'] ?? null;
        if (!is_array($receipt) || count($receipt) !== count($receiptKeys) ||
            array_diff($receiptKeys, array_keys($receipt)) ||
            !is_array($provider) || count($provider) !== count($providerKeys) ||
            array_diff($providerKeys, array_keys($provider)) ||
            $provider['name'] !== 'openai-responses' ||
            !is_int($provider['inputTokens']) || !is_int($provider['outputTokens']) ||
            ($provider['requestId'] !== null && (!is_string($provider['requestId']) ||
                preg_match('/\Areq_[A-Za-z0-9_-]{1,128}\z/D', $provider['requestId']) !== 1))) {
            throw new RuntimeException(self::DENIED);
        }
        if (($receipt['schemaVersion'] ?? null) !== 'sites.onepage-provider-response.v1' ||
            ($receipt['workerVersion'] ?? null) !== self::VERSION ||
            ($receipt['executionMode'] ?? null) !== 'provider-response' ||
            ($receipt['taskRef'] ?? null) !== $task['taskRef'] ||
            ($receipt['correlationRef'] ?? null) !== $task['correlationRef'] ||
            ($receipt['taskAgentVersion'] ?? null) !== $task['agentVersion'] ||
            ($receipt['briefRevision'] ?? null) !== $task['briefRevision'] ||
            ($receipt['briefSha256'] ?? null) !== $task['briefSha256'] ||
            ($receipt['taskSha256'] ?? null) !== $taskHash ||
            !isset($receipt['copy'], $receipt['copySha256']) ||
            !is_array($receipt['copy']) || !is_string($receipt['copySha256']) ||
            !hash_equals($receipt['copySha256'], hash('sha256', json_encode($receipt['copy'],
                JSON_THROW_ON_ERROR | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES))) ||
            ($receipt['provider']['model'] ?? null) !== $model ||
            ($receipt['provider']['requestSha256'] ?? null) !== $requestHash ||
            ($receipt['provider']['clientRequestId'] ?? null) !== $clientRequestId) {
            throw new RuntimeException(self::DENIED);
        }
        // Recheck stored output against the current copy contract as well.
        // A historical response that no longer fits the consumer never
        // authorizes another provider attempt for this task.
        $cachedProvider = [
            'id' => $receipt['provider']['responseRef'] ?? null,
            'model' => $model, 'status' => 'completed',
            'output' => [[
                'type' => 'message', 'role' => 'assistant', 'status' => 'completed',
                'content' => [['type' => 'output_text', 'text' => json_encode($receipt['copy'],
                    JSON_THROW_ON_ERROR | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES)]],
            ]],
            'usage' => [
                'input_tokens' => $receipt['provider']['inputTokens'],
                'output_tokens' => $receipt['provider']['outputTokens'],
                'total_tokens' => $receipt['provider']['inputTokens'] + $receipt['provider']['outputTokens'],
            ],
        ];
        $accepted = OnepageResponsesStructuredBoundary::accept(
            json_encode($task, JSON_THROW_ON_ERROR | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES),
            json_encode($cachedProvider, JSON_THROW_ON_ERROR | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES),
            $model,
        );
        if (!hash_equals($receipt['copySha256'], $accepted['acceptedCopySha256'])) {
            throw new RuntimeException(self::DENIED);
        }
        return $json;
    }
}
