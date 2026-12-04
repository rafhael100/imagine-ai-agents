<?php
declare(strict_types=1);

namespace Imagine\Agents\Integration;

use RuntimeException;
use Throwable;

require_once __DIR__.'/OnepageCopyProcessWorker.php';
require_once __DIR__.'/OnepageResponsesStructuredBoundary.php';

/** Pure validation shared by durable replay and read-only receipt recovery. */
final class OnepageResponsesStoredReceipt
{
    public const WORKER_VERSION = 'imagine.onepage-responses-worker.v1';
    private const DENIED = 'ONEPAGE_PROVIDER_DENIED';

    public static function validate(
        #[\SensitiveParameter] array $row,
        #[\SensitiveParameter] array $task,
        string $taskHash,
        string $model,
        string $requestHash,
        string $clientRequestId,
    ): string {
        try {
            $json = $row['receipt_json'] ?? null;
            if (!is_string($json) || $json === '' || strlen($json) > 8192 ||
                !isset($row['receipt_sha256']) || !is_string($row['receipt_sha256']) ||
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
                ($receipt['workerVersion'] ?? null) !== self::WORKER_VERSION ||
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
        } catch (Throwable) {
            throw new RuntimeException(self::DENIED);
        }
    }
}
