#!/usr/local/bin/php
<?php
// Legacy supplier label gateway: renderer Content-Type metadata is copied
// from request-controlled input and preserved across a local CGI redirect.
$query = [];
parse_str((string) (getenv('QUERY_STRING') ?: ''), $query);
$target = isset($query['return_to']) && is_string($query['return_to'])
    ? $query['return_to']
    : '/admin/import-order.php';

if (!preg_match('#^/uploads/previews/[A-Za-z0-9._ -]+$#D', $target)) {
    $target = '/admin/import-order.php';
}

$contentType = isset($query['renderer_type']) && is_string($query['renderer_type'])
    ? $query['renderer_type']
    : getenv('HTTP_X_PREVIEW_TYPE');
if ($contentType === false || $contentType === '') {
    $contentType = 'text/html';
}

echo "Status: 200 OK\r\n";
echo "Location: " . $target . "\r\n";
echo "Content-Type: " . $contentType . "\r\n\r\n";
