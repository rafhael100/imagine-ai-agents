<?php
declare(strict_types=1);

namespace Imagine\Agents\Integration;

use DateTimeImmutable;
use DateTimeZone;
use PDO;
use RuntimeException;
use Throwable;

require_once __DIR__.'/OnepageResponsesStoredReceipt.php';

/**
 * Inspect one existing attempt without claiming, executing or resetting it.
 * The host supplies the private ledger and original task; neither a matching
 * record nor an absent record grants permission to send or publish anything.
 */
final class OnepageResponsesAttemptReader
{
    public const DENIED = 'ONEPAGE_PROVIDER_READ_DENIED';
    public const RECONCILE = 'ONEPAGE_PROVIDER_RECONCILIATION_REQUIRED';
    public const NOT_FOUND = 'ONEPAGE_PROVIDER_RESULT_NOT_FOUND';

    // SQLite preserves the original table definition, omitting IF NOT EXISTS.
    // Accept the current worker layout with whitespace differences only. A
    // future migration needs an explicit reader compatibility decision.
    private const TABLE_SQL = <<<'SQL'
CREATE TABLE onepage_provider_runs (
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
)
SQL;

    public static function inspect(
        #[\SensitiveParameter] string $taskJson,
        string $model,
        string $databasePath,
    ): array {
        return self::read($taskJson, $model, $databasePath)['inspection'];
    }

    /** Return the stored receipt's exact bytes, never a reconstructed receipt. */
    public static function receipt(
        #[\SensitiveParameter] string $taskJson,
        string $model,
        string $databasePath,
    ): string {
        $read = self::read($taskJson, $model, $databasePath);
        if ($read['inspection']['state'] === 'completed') return $read['receipt'];
        if ($read['inspection']['reconciliationRequired']) throw new RuntimeException(self::RECONCILE);
        throw new RuntimeException(self::NOT_FOUND);
    }

    private static function read(
        #[\SensitiveParameter] string $taskJson,
        string $model,
        string $databasePath,
    ): array {
        $db = null;
        try {
            $body = OnepageResponsesStructuredBoundary::request($taskJson, $model);
            $task = json_decode($taskJson, true, 8, JSON_THROW_ON_ERROR);
            $taskHash = hash('sha256', $taskJson);
            $requestHash = hash('sha256', $body);
            $clientRequestId = 'onepage-'.hash('sha256',
                OnepageResponsesStoredReceipt::WORKER_VERSION."\n".$task['taskRef']."\n".
                $taskHash."\n".$model."\n".$requestHash);
            $identity = self::privateFile($databasePath);
            $db = new PDO('sqlite:'.$databasePath, null, null, [
                PDO::SQLITE_ATTR_OPEN_FLAGS => PDO::SQLITE_OPEN_READONLY,
                PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
                PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
            ]);
            $db->exec('PRAGMA query_only = ON');
            $db->exec('PRAGMA busy_timeout = 1000');
            $db->exec('PRAGMA trusted_schema = OFF');
            if ((int)$db->query('PRAGMA query_only')->fetchColumn() !== 1) throw new RuntimeException();
            // A deferred read transaction gives schema and row the same snapshot.
            // Do not use immutable=1: committed results may still be in the WAL.
            $db->beginTransaction();
            $inspection = [
                'schemaVersion' => 'sites.onepage-provider-attempt.v1',
                'workerVersion' => OnepageResponsesStoredReceipt::WORKER_VERSION,
                'state' => 'uninitialized',
                'taskRef' => $task['taskRef'], 'correlationRef' => $task['correlationRef'],
                'taskSha256' => $taskHash, 'model' => $model,
                'requestSha256' => $requestHash, 'clientRequestId' => $clientRequestId,
                'createdAt' => null, 'updatedAt' => null,
                'receiptAvailable' => false, 'receiptSha256' => null,
                'reconciliationRequired' => false, 'automaticRetryAllowed' => false,
            ];
            $receipt = null;
            $schema = $db->prepare("SELECT type, name, tbl_name,
                CASE WHEN length(sql) <= 4096 THEN sql ELSE NULL END AS sql
                FROM sqlite_schema WHERE name = :name COLLATE NOCASE LIMIT 2");
            $schema->execute(['name' => 'onepage_provider_runs']);
            $tables = $schema->fetchAll();
            if ($tables !== []) {
                if (count($tables) !== 1 || $tables[0]['type'] !== 'table' ||
                    $tables[0]['name'] !== 'onepage_provider_runs' ||
                    $tables[0]['tbl_name'] !== 'onepage_provider_runs' ||
                    !is_string($tables[0]['sql']) ||
                    preg_replace('/\s+/', ' ', trim($tables[0]['sql'])) !==
                        preg_replace('/\s+/', ' ', trim(self::TABLE_SQL))) {
                    throw new RuntimeException();
                }
                $triggers = $db->prepare("SELECT name FROM sqlite_schema
                    WHERE type = 'trigger' AND tbl_name = :name COLLATE NOCASE LIMIT 2");
                $triggers->execute(['name' => 'onepage_provider_runs']);
                if ($triggers->fetch() !== false) throw new RuntimeException();
                // Select one task only. Bound receipt material before transferring
                // it into PHP; an oversized/invalid value remains an integrity error.
                $query = $db->prepare("SELECT task_ref, task_sha256, model, request_sha256,
                    client_request_id, status, receipt_sha256, error_code, created_at, updated_at,
                    CASE WHEN length(CAST(receipt_json AS BLOB)) BETWEEN 1 AND 8192
                        THEN receipt_json ELSE NULL END AS receipt_json,
                    typeof(receipt_json) AS receipt_type,
                    length(CAST(receipt_json AS BLOB)) AS receipt_size
                    FROM onepage_provider_runs WHERE task_ref = :task LIMIT 2");
                $query->execute(['task' => $task['taskRef']]);
                $rows = $query->fetchAll();
                if (count($rows) > 1) throw new RuntimeException();
                $inspection['state'] = 'absent';
                if ($rows !== []) {
                    $row = $rows[0];
                    if ($row['task_ref'] !== $task['taskRef'] || $row['task_sha256'] !== $taskHash ||
                        $row['model'] !== $model || $row['request_sha256'] !== $requestHash ||
                        $row['client_request_id'] !== $clientRequestId ||
                        !in_array($row['status'], ['started', 'completed', 'indeterminate'], true)) {
                        throw new RuntimeException();
                    }
                    self::timestamp($row['created_at']);
                    self::timestamp($row['updated_at']);
                    if ($row['status'] === 'completed') {
                        if ($row['error_code'] !== null || $row['receipt_type'] !== 'text' ||
                            !is_int($row['receipt_size']) || $row['receipt_size'] < 1 ||
                            $row['receipt_size'] > 8192) throw new RuntimeException();
                        $receipt = OnepageResponsesStoredReceipt::validate(
                            $row, $task, $taskHash, $model, $requestHash, $clientRequestId,
                        );
                        $inspection['receiptAvailable'] = true;
                        $inspection['receiptSha256'] = $row['receipt_sha256'];
                    } else {
                        if ($row['receipt_type'] !== 'null' || $row['receipt_json'] !== null ||
                            $row['receipt_size'] !== null || $row['receipt_sha256'] !== null ||
                            $row['error_code'] !== ($row['status'] === 'started' ? null : self::RECONCILE)) {
                            throw new RuntimeException();
                        }
                        $inspection['reconciliationRequired'] = true;
                    }
                    $inspection['state'] = $row['status'];
                    $inspection['createdAt'] = $row['created_at'];
                    $inspection['updatedAt'] = $row['updated_at'];
                }
            }
            $db->commit();
            if (self::privateFile($databasePath) !== $identity) throw new RuntimeException();
            return ['inspection' => $inspection, 'receipt' => $receipt];
        } catch (Throwable) {
            if ($db instanceof PDO && $db->inTransaction()) {
                try { $db->rollBack(); } catch (Throwable) {}
            }
            throw new RuntimeException(self::DENIED);
        } finally {
            $db = null;
        }
    }

    /** Existing private file; no owner-write requirement and no file creation. */
    private static function privateFile(string $path): array
    {
        if (!str_starts_with($path, '/') || str_contains($path, "\0")) throw new RuntimeException();
        clearstatcache(true, $path);
        if (is_link($path) || !is_file($path) || !is_readable($path) || realpath($path) !== $path) {
            throw new RuntimeException();
        }
        $stat = lstat($path);
        if ($stat === false || ($stat['mode'] & 0077) !== 0) throw new RuntimeException();
        $parent = dirname($path);
        while (true) {
            clearstatcache(true, $parent);
            $mode = fileperms($parent);
            if ($mode === false || is_link($parent) || ($mode & 0022) !== 0) throw new RuntimeException();
            if ($parent === '/') break;
            $parent = dirname($parent);
        }
        return ['device' => $stat['dev'], 'inode' => $stat['ino']];
    }

    private static function timestamp(mixed $value): void
    {
        if (!is_string($value) || preg_match('/\A[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2}\z/D', $value) !== 1) {
            throw new RuntimeException();
        }
        $date = DateTimeImmutable::createFromFormat('!Y-m-d H:i:s', $value, new DateTimeZone('UTC'));
        if ($date === false || $date->format('Y-m-d H:i:s') !== $value) throw new RuntimeException();
    }
}
