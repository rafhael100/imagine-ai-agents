<?php
declare(strict_types=1);

namespace Imagine\Agents\Integration;

use RuntimeException;

/** Bounded JSON decoding that also rejects duplicate keys after escape decoding. */
final class OnepageJson
{
    public static function decode(string $json, int $depth = 16): mixed
    {
        if ($json === '' || strlen($json) > 16384 || $depth < 1 || $depth > 32 ||
            !mb_check_encoding($json, 'UTF-8')) {
            throw new RuntimeException('ONEPAGE_JSON_DENIED');
        }
        // PHP validates the JSON grammar and UTF-8, but silently overwrites
        // duplicate object keys. Walk the validated bytes to reject ambiguity.
        $decoded = json_decode($json, false, $depth, JSON_THROW_ON_ERROR);
        $offset = 0;
        self::value($json, $offset);
        self::space($json, $offset);
        if ($offset !== strlen($json)) throw new RuntimeException('ONEPAGE_JSON_DENIED');
        return $decoded;
    }

    private static function value(string $json, int &$offset): void
    {
        self::space($json, $offset);
        $char = $json[$offset] ?? '';
        if ($char === '{') {
            ++$offset;
            self::space($json, $offset);
            $seen = [];
            if (($json[$offset] ?? '') !== '}') {
                while (true) {
                    self::space($json, $offset);
                    $key = json_decode(self::stringToken($json, $offset), true, 2, JSON_THROW_ON_ERROR);
                    $index = "\0".$key; // Prevent PHP's numeric-key coercion.
                    if (isset($seen[$index])) throw new RuntimeException('ONEPAGE_JSON_DENIED');
                    $seen[$index] = true;
                    self::space($json, $offset);
                    self::take($json, $offset, ':');
                    self::value($json, $offset);
                    self::space($json, $offset);
                    if (($json[$offset] ?? '') !== ',') break;
                    ++$offset;
                }
            }
            self::take($json, $offset, '}');
            return;
        }
        if ($char === '[') {
            ++$offset;
            self::space($json, $offset);
            if (($json[$offset] ?? '') !== ']') {
                while (true) {
                    self::value($json, $offset);
                    self::space($json, $offset);
                    if (($json[$offset] ?? '') !== ',') break;
                    ++$offset;
                }
            }
            self::take($json, $offset, ']');
            return;
        }
        if ($char === '"') {
            self::stringToken($json, $offset);
            return;
        }
        $start = $offset;
        while ($offset < strlen($json) &&
            !str_contains(",]} \t\r\n", $json[$offset])) ++$offset;
        if ($offset === $start) throw new RuntimeException('ONEPAGE_JSON_DENIED');
    }

    private static function stringToken(string $json, int &$offset): string
    {
        $start = $offset;
        self::take($json, $offset, '"');
        while ($offset < strlen($json)) {
            $char = $json[$offset++];
            if ($char === '\\') { ++$offset; continue; }
            if ($char === '"') return substr($json, $start, $offset - $start);
        }
        throw new RuntimeException('ONEPAGE_JSON_DENIED');
    }

    private static function space(string $json, int &$offset): void
    {
        while ($offset < strlen($json) && str_contains(" \t\r\n", $json[$offset])) ++$offset;
    }

    private static function take(string $json, int &$offset, string $expected): void
    {
        if (($json[$offset] ?? '') !== $expected) throw new RuntimeException('ONEPAGE_JSON_DENIED');
        ++$offset;
    }
}
