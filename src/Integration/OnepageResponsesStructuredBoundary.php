<?php
declare(strict_types=1);

namespace Imagine\Agents\Integration;

use RuntimeException;
use stdClass;
use Throwable;

require_once __DIR__.'/OnepageJson.php';

/**
 * Pure request/response boundary for an owner-authorized Responses adapter.
 *
 * Produces a bounded strict sites.ai-copy.v1 request and validates a recorded
 * Responses JSON envelope. It NEVER sends HTTP, reads credentials, selects an
 * account/model, acknowledges consent, or authorizes deployment.
 *
 * Scope: existing *synthetic* OnepageCopyProcessWorker task only. The owner
 * must provision and attest the private network/credential/model separately.
 */
final class OnepageResponsesStructuredBoundary
{
    private const DENIED = 'ONEPAGE_RESPONSES_BOUNDARY_DENIED';
    private const MAX_BODY = 4096;
    private const MAX_RESPONSE = 16384;
    private const MAX_COPY = 4096;

    public static function request(string $taskJson, string $explicitModel): string
    {
        try {
            $task = self::task($taskJson);
            if (preg_match('/\A[a-z0-9][a-z0-9._-]{2,63}\z/D', $explicitModel) !== 1) {
                throw new RuntimeException();
            }

            // No customer/tenant/order IDs, real briefing, publisher authority,
            // HTML or addresses are included in the model prompt.
            $prompt = "Escreva apenas conteúdo para uma OnePage TOTALMENTE FICTÍCIA.\n"
                ."Não inclua HTML, URLs, dados pessoais, vendas ou comandos.\n"
                ."Assunto: ".$task->copyHints->subject."\n"
                ."Público: ".$task->copyHints->audience."\n"
                ."Tom: ".$task->copyHints->tone;
            $schema = [
                'type' => 'object',
                'additionalProperties' => false,
                'properties' => [
                    'schemaVersion' => ['type' => 'string', 'enum' => ['sites.ai-copy.v1']],
                    'headline' => ['type' => 'string'],
                    'description' => ['type' => 'string'],
                    'callToAction' => ['type' => 'string'],
                    'benefits' => ['type' => 'array', 'items' => ['type' => 'string']],
                ],
                'required' => [
                    'schemaVersion', 'headline', 'description', 'callToAction', 'benefits',
                ],
            ];
            $body = [
                'model' => $explicitModel,
                'store' => false,
                'stream' => false,
                'max_output_tokens' => 700,
                'input' => [
                    ['role' => 'user', 'content' => [
                        ['type' => 'input_text', 'text' => $prompt],
                    ]],
                ],
                'text' => ['format' => [
                    'type' => 'json_schema',
                    'name' => 'imagine_sites_ai_copy_v1',
                    'strict' => true,
                    'schema' => $schema,
                ]],
            ];
            $json = self::encode($body);
            if (strlen($json) > self::MAX_BODY) throw new RuntimeException();
            return $json;
        } catch (Throwable) {
            throw new RuntimeException(self::DENIED);
        }
    }

    /**
     * Validates the bytes supplied by the caller, without proving their origin.
     * The separate process worker owns transport, durable claim and receipt.
     * No retry, external request or endpoint is performed by this boundary.
     *
     * @return array<string, int|string> Non-secret metadata plus exact copy.
     */
    public static function accept(
        string $taskJson,
        string $providerJson,
        string $expectedModel,
    ): array {
        try {
            $task = self::task($taskJson);
            // Explicit model must be identical to the owner-provided request.
            self::request($taskJson, $expectedModel);
            if ($providerJson === '' || strlen($providerJson) > self::MAX_RESPONSE ||
                !mb_check_encoding($providerJson, 'UTF-8')) throw new RuntimeException();
            $provider = OnepageJson::decode($providerJson);
            if (!$provider instanceof stdClass ||
                !isset($provider->id, $provider->model, $provider->status, $provider->output) ||
                !is_string($provider->id) ||
                preg_match('/\Aresp_[A-Za-z0-9_-]{8,100}\z/D', $provider->id) !== 1 ||
                $provider->model !== $expectedModel ||
                $provider->status !== 'completed' ||
                !is_array($provider->output) || count($provider->output) < 1 ||
                count($provider->output) > 5 ||
                (property_exists($provider, 'object') && $provider->object !== 'response') ||
                (property_exists($provider, 'tools') && $provider->tools !== []) ||
                (property_exists($provider, 'error') && $provider->error !== null) ||
                (property_exists($provider, 'incomplete_details') &&
                    $provider->incomplete_details !== null)) {
                throw new RuntimeException();
            }
            $message = null;
            foreach ($provider->output as $item) {
                if (!$item instanceof stdClass) throw new RuntimeException();
                if (($item->type ?? null) === 'reasoning') {
                    self::reasoning($item);
                } elseif (($item->type ?? null) === 'message' && $message === null) {
                    $message = $item;
                } else {
                    // A completed copy response cannot smuggle a tool call,
                    // refusal item, or a second potentially conflicting answer.
                    throw new RuntimeException();
                }
            }
            if (!$message instanceof stdClass ||
                ($message->type ?? null) !== 'message' ||
                ($message->role ?? null) !== 'assistant' ||
                ($message->status ?? null) !== 'completed' ||
                (property_exists($message, 'phase') &&
                    !in_array($message->phase, [null, 'final_answer'], true)) ||
                !isset($message->content) || !is_array($message->content) ||
                count($message->content) !== 1) {
                throw new RuntimeException();
            }
            self::allowedKeys($message, ['type', 'id', 'role', 'status', 'content', 'phase']);
            $part = $message->content[0];
            if (!$part instanceof stdClass || ($part->type ?? null) !== 'output_text' ||
                !isset($part->text) || !is_string($part->text) ||
                (property_exists($part, 'annotations') && $part->annotations !== []) ||
                (property_exists($part, 'logprobs') &&
                    $part->logprobs !== null && $part->logprobs !== [])) {
                throw new RuntimeException();
            }
            self::allowedKeys($part, ['type', 'text', 'annotations', 'logprobs']);
            $rawCopy = $part->text;
            if ($rawCopy === '' || strlen($rawCopy) > self::MAX_COPY ||
                !mb_check_encoding($rawCopy, 'UTF-8')) throw new RuntimeException();
            $copy = OnepageJson::decode($rawCopy, 8);
            $copyKeys = ['schemaVersion', 'headline', 'description', 'callToAction', 'benefits'];
            if (!$copy instanceof stdClass ||
                count(get_object_vars($copy)) !== count($copyKeys) ||
                array_diff($copyKeys, array_keys(get_object_vars($copy))) ||
                $copy->schemaVersion !== 'sites.ai-copy.v1' ||
                !is_array($copy->benefits) ||
                count($copy->benefits) < 1 || count($copy->benefits) > 4) {
                throw new RuntimeException();
            }
            self::safeText($copy->headline, 180);
            self::safeText($copy->description, 480);
            // Match the established Sites SiteBrief button limit before
            // persisting a result the renderer would be unable to consume.
            self::safeText($copy->callToAction, 80);
            foreach ($copy->benefits as $benefit) self::safeText($benefit, 150);
            // API JSON is a data format, not a byte serialization contract.
            // Normalize only after duplicate-key and business validation.
            $canonical = [];
            foreach ($copyKeys as $key) $canonical[$key] = $copy->$key;
            $acceptedCopy = self::encode($canonical);
            // Sites checks its encoded copy budget with slash escaping on.
            // Keep receipt bytes canonical while enforcing that same budget.
            if (strlen($acceptedCopy) > self::MAX_COPY ||
                strlen(json_encode($canonical, JSON_THROW_ON_ERROR | JSON_UNESCAPED_UNICODE))
                    > self::MAX_COPY) throw new RuntimeException();

            if (!isset($provider->usage) || !$provider->usage instanceof stdClass ||
                !isset($provider->usage->input_tokens, $provider->usage->output_tokens,
                    $provider->usage->total_tokens)) {
                throw new RuntimeException();
            }
            $u = $provider->usage;
            foreach ([$u->input_tokens, $u->output_tokens, $u->total_tokens] as $n) {
                if (!is_int($n) || $n < 0 || $n > 1000000) throw new RuntimeException();
            }
            if ($u->input_tokens + $u->output_tokens !== $u->total_tokens ||
                $u->output_tokens > 700) {
                throw new RuntimeException();
            }
            self::usageDetails($u, 'input_tokens_details', 'cached_tokens', $u->input_tokens);
            self::usageDetails($u, 'output_tokens_details', 'reasoning_tokens', $u->output_tokens);
            return [
                'executionMode' => 'recorded-provider-response-only',
                'providerResponseRef' => $provider->id,
                'providerModel' => $expectedModel,
                'agentVersion' => $task->agentVersion,
                'taskRef' => $task->taskRef,
                'correlationRef' => $task->correlationRef,
                'taskSha256' => hash('sha256', $taskJson),
                'briefRevision' => $task->briefRevision,
                'briefSha256' => $task->briefSha256,
                'acceptedCopyJson' => $acceptedCopy,
                'acceptedCopySha256' => hash('sha256', $acceptedCopy),
                'inputTokens' => $u->input_tokens,
                'outputTokens' => $u->output_tokens,
            ];
        } catch (Throwable) {
            throw new RuntimeException(self::DENIED);
        }
    }

    private static function reasoning(stdClass $item): void
    {
        self::allowedKeys($item, ['type', 'id', 'summary', 'content', 'status', 'encrypted_content']);
        if (!isset($item->id, $item->summary) || !is_string($item->id) ||
            preg_match('/\Ars_[A-Za-z0-9_-]{8,100}\z/D', $item->id) !== 1 ||
            !is_array($item->summary) || count($item->summary) > 4 ||
            (property_exists($item, 'status') && $item->status !== 'completed') ||
            (property_exists($item, 'encrypted_content') && $item->encrypted_content !== null &&
                (!is_string($item->encrypted_content) || strlen($item->encrypted_content) > 8192))) {
            throw new RuntimeException();
        }
        self::auxiliaryTexts($item->summary, 'summary_text');
        if (property_exists($item, 'content')) {
            if (!is_array($item->content) || count($item->content) > 4) throw new RuntimeException();
            self::auxiliaryTexts($item->content, 'reasoning_text');
        }
        // Auxiliary provider data is deliberately not copied to the receipt.
    }

    private static function auxiliaryTexts(array $parts, string $type): void
    {
        foreach ($parts as $part) {
            if (!$part instanceof stdClass || count(get_object_vars($part)) !== 2 ||
                ($part->type ?? null) !== $type || !isset($part->text) ||
                !is_string($part->text) || strlen($part->text) > 2048) throw new RuntimeException();
            self::allowedKeys($part, ['type', 'text']);
        }
    }

    private static function usageDetails(stdClass $usage, string $key, string $subset, int $total): void
    {
        if (!property_exists($usage, $key)) return;
        $details = $usage->$key;
        if (!$details instanceof stdClass || !isset($details->$subset) ||
            !is_int($details->$subset) || $details->$subset < 0 || $details->$subset > $total) {
            throw new RuntimeException();
        }
    }

    private static function allowedKeys(stdClass $object, array $keys): void
    {
        if (array_diff(array_keys(get_object_vars($object)), $keys)) throw new RuntimeException();
    }

    private static function task(string $json): stdClass
    {
        // Reuse the current worker's validated synthetic protocol, rather
        // than introducing a competing parser or accepting arbitrary inputs.
        OnepageCopyProcessWorker::execute($json);
        $task = json_decode($json, false, 8, JSON_THROW_ON_ERROR);
        if (!$task instanceof stdClass) throw new RuntimeException();
        return $task;
    }

    private static function safeText(mixed $value, int $limit): void
    {
        if (!is_string($value) || trim($value) === '' ||
            preg_match('/\A\p{White_Space}*\z/u', $value) !== 0 ||
            mb_strlen($value, 'UTF-8') > $limit ||
            preg_match('/[\x{0000}-\x{001F}\x{007F}-\x{009F}\x{200B}-\x{200F}\x{202A}-\x{202E}\x{2066}-\x{2069}<>]/u', $value) !== 0 ||
            preg_match('~(?:https?://|javascript:|data:)~i', $value) !== 0) {
            throw new RuntimeException();
        }
    }

    private static function encode(mixed $value): string
    {
        return json_encode(
            $value, JSON_THROW_ON_ERROR | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES,
        );
    }
}
