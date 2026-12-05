<?php
declare(strict_types=1);
require_once __DIR__ . '/config.php';
if (session_status() !== PHP_SESSION_ACTIVE) session_start();
header('Content-Type: application/json; charset=utf-8');

if (empty($_SESSION['user_id']) || ($_SESSION['role'] ?? 'user') !== 'admin') {
    http_response_code(403);
    echo json_encode(['error' => 'administrator role required']);
    exit;
}
if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    http_response_code(405);
    echo json_encode(['error' => 'POST required']);
    exit;
}
$xml = (string)($_POST['manage_api'] ?? '');
if ($xml === '' || strlen($xml) > 65536) {
    http_response_code(400);
    echo json_encode(['error' => 'manage_api XML is required']);
    exit;
}

libxml_use_internal_errors(true);
$document = simplexml_load_string($xml, 'SimpleXMLElement', LIBXML_NOENT | LIBXML_DTDLOAD | LIBXML_DTDATTR);
if ($document === false) {
    http_response_code(400);
    echo json_encode(['error' => 'invalid XML document']);
    exit;
}

$method = strtoupper((string)($document->method ?? 'GET'));
$uri = (string)($document->uri ?? '/documentation');
$payload = [];
if (isset($document->user)) {
    $payload['username'] = (string)($document->user->username ?? '');
    $payload['password'] = (string)($document->user->password ?? '');
}
if (isset($document->message)) {
    $payload['text'] = (string)$document->text;
}
$token = (string)($document->token ?? '');
if ($token !== '') {
    $forwardHeaders = ['Content-Type: application/json', 'x-access-token: ' . $token];
} else {
    $forwardHeaders = ['Content-Type: application/json'];
}
if (isset($document->message)) {
    $payload['text'] = (string)$document->message;
}
if (!in_array($method, ['GET', 'POST'], true) || !str_starts_with($uri, '/') || str_contains($uri, '://')) {
    http_response_code(400);
    echo json_encode(['error' => 'unsupported API request']);
    exit;
}

$handle = curl_init('http://127.0.0.1:3000' . $uri);
curl_setopt_array($handle, [
    CURLOPT_RETURNTRANSFER => true,
    CURLOPT_CUSTOMREQUEST => $method,
    CURLOPT_CONNECTTIMEOUT => 3,
    CURLOPT_TIMEOUT => 8,
    CURLOPT_HTTPHEADER => $forwardHeaders,
]);
if ($method === 'POST') curl_setopt($handle, CURLOPT_POSTFIELDS, json_encode($payload));
$result = curl_exec($handle);
$status = (int)curl_getinfo($handle, CURLINFO_RESPONSE_CODE);
$error = curl_error($handle);
curl_close($handle);

if ($result === false) {
    http_response_code(502);
    echo json_encode(['error' => 'internal API unavailable', 'detail' => $error]);
    exit;
}
http_response_code($status ?: 200);
echo $result;
