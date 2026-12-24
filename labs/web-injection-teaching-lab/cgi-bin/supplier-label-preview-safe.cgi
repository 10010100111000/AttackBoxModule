#!/usr/local/bin/php
<?php
// Safer replacement: never trust renderer metadata as an Apache handler.
// Use a client-side redirect rather than a server-side internal redirect.
$query = [];
parse_str((string) (getenv('QUERY_STRING') ?: ''), $query);
$target = isset($query['return_to']) && is_string($query['return_to'])
    ? $query['return_to']
    : '/admin/import-order.php';

if (!preg_match('#^/uploads/previews/[A-Za-z0-9._ -]+$#D', $target)) {
    $target = '/admin/import-order.php';
}

echo "Status: 302 Found\r\n";
echo "Location: " . $target . "\r\n";
echo "Content-Type: text/plain; charset=utf-8\r\n\r\n";
echo "Redirecting to supplier preview.\n";
