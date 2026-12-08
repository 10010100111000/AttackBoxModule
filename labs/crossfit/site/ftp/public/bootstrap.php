<?php
$origin = $_SERVER['HTTP_ORIGIN'] ?? '';
if ($origin === 'http://gym.trytopwn.test') {
    header('Access-Control-Allow-Origin: http://gym.trytopwn.test');
    header('Access-Control-Allow-Credentials: true');
    header('Vary: Origin');
}
if (($_SERVER['REQUEST_METHOD'] ?? 'GET') === 'OPTIONS') {
    header('Access-Control-Allow-Methods: GET, POST, OPTIONS');
    header('Access-Control-Allow-Headers: Content-Type');
    http_response_code(204);
    exit;
}

ini_set('session.use_strict_mode', '1');
ini_set('session.cookie_httponly', '1');
ini_set('session.cookie_samesite', 'Lax');
session_start();

function ftp_db(): PDO
{
    static $pdo = null;
    if ($pdo instanceof PDO) return $pdo;
    $pdo = new PDO('mysql:host=localhost;dbname=ftphosting;charset=utf8mb4', 'ftpweb', 'PortalDb-2026!', [
        PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
        PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC
    ]);
    return $pdo;
}

function csrf_token(): string
{
    if (empty($_SESSION['_token'])) $_SESSION['_token'] = bin2hex(random_bytes(20));
    return $_SESSION['_token'];
}

function csrf_check(): void
{
    $token = (string)($_POST['_token'] ?? '');
    if ($token === '' || !hash_equals(csrf_token(), $token)) {
        http_response_code(419);
        exit('Page expired. Please reload the form.');
    }
}

function portal_header(string $title): void
{
    echo '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>' .
      htmlspecialchars($title, ENT_QUOTES, 'UTF-8') .
      '</title><link rel="stylesheet" href="/assets/portal.css"></head><body><main class="container">';
}

function portal_footer(): void
{
    echo '</main></body></html>';
}
