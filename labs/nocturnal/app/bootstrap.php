<?php
declare(strict_types=1);
session_start();

define('NOCTURNAL_ROOT', dirname(__DIR__));
define('NOCTURNAL_ENV', NOCTURNAL_ROOT . '/.env');

function nocturnal_env(): array {
    static $values = null;
    if ($values !== null) return $values;
    $values = [];
    if (is_file(NOCTURNAL_ENV)) {
        foreach (file(NOCTURNAL_ENV, FILE_IGNORE_NEW_LINES | FILE_SKIP_EMPTY_LINES) as $line) {
            if (strpos($line, '=') === false || strpos(trim($line), '#') === 0) continue;
            [$key, $value] = explode('=', $line, 2);
            $values[trim($key)] = trim($value);
        }
    }
    return $values;
}

function db(): PDO {
    static $pdo = null;
    if ($pdo === null) {
        $env = nocturnal_env();
        $path = $env['DB_PATH'] ?? '/var/www/nocturnal_database/nocturnal_database.db';
        $pdo = new PDO('sqlite:' . $path, null, null, [
            PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
            PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
        ]);
    }
    return $pdo;
}

function current_user(): ?array {
    if (empty($_SESSION['username'])) return null;
    $stmt = db()->prepare('SELECT id, username, role FROM users WHERE username = ?');
    $stmt->execute([$_SESSION['username']]);
    $user = $stmt->fetch();
    return $user ?: null;
}

function require_login(): array {
    $user = current_user();
    if ($user === null) {
        header('Location: /login.php');
        exit;
    }
    return $user;
}

function cleanEntry(string $entry) {
    $blacklist_chars = [';', '&', '|', '$', ' ', chr(96), '{', '}', '&&'];
    foreach ($blacklist_chars as $char) {
        if (strpos($entry, $char) !== false) return false;
    }
    return htmlspecialchars($entry, ENT_QUOTES, 'UTF-8');
}

function h(string $value): string {
    return htmlspecialchars($value, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
}
