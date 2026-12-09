<?php
declare(strict_types=1);
$global_tokens_file = '/var/lib/guardian/csrf-tokens.json';

function get_token_pool(): array
{
    global $global_tokens_file;
    if (!is_file($global_tokens_file)) return [];
    $data = json_decode((string) file_get_contents($global_tokens_file), true);
    return is_array($data) ? $data : [];
}

function add_token_to_pool(string $token): void
{
    global $global_tokens_file;
    $tokens = get_token_pool();
    $tokens[] = $token;
    file_put_contents($global_tokens_file, json_encode($tokens), LOCK_EX);
}

function is_valid_token(string $token): bool
{
    return in_array($token, get_token_pool(), true);
}
