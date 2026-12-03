<?php

declare(strict_types=1);

$database = $argv[1] ?? '/var/www/app/database/database.sqlite';
$directory = dirname($database);
if (!is_dir($directory) && !mkdir($directory, 0775, true) && !is_dir($directory)) {
    throw new RuntimeException("Unable to create database directory: {$directory}");
}

$passwordHash = password_hash(bin2hex(random_bytes(32)), PASSWORD_BCRYPT, ['cost' => 12]);
if ($passwordHash === false) {
    throw new RuntimeException('Unable to create the placeholder Hish password hash');
}

$pdo = new PDO('sqlite:' . $database, null, null, [
    PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
]);

$pdo->exec(<<<'SQL'
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    email_verified_at DATETIME NULL,
    password VARCHAR(255) NOT NULL,
    remember_token VARCHAR(100) NULL,
    avatar_path TEXT NULL,
    created_at DATETIME NULL,
    updated_at DATETIME NULL
)
SQL);

$columns = $pdo->query("PRAGMA table_info(users)")->fetchAll(PDO::FETCH_COLUMN, 1);
if (!in_array('avatar_path', $columns, true)) {
    $pdo->exec('ALTER TABLE users ADD COLUMN avatar_path TEXT NULL');
}

$statement = $pdo->prepare(<<<'SQL'
INSERT INTO users (id, name, email, email_verified_at, password, remember_token, created_at, updated_at)
VALUES (1, :name, :email, CURRENT_TIMESTAMP, :password, NULL, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
ON CONFLICT(id) DO UPDATE SET
    name = excluded.name,
    email = excluded.email,
    email_verified_at = excluded.email_verified_at,
    password = excluded.password,
    updated_at = CURRENT_TIMESTAMP
SQL);
$statement->execute([
    'name' => 'Hish',
    'email' => 'hish@environment.test',
    'password' => $passwordHash,
]);

// Store genuine mailing list opt-ins independently from authenticated users.
// The initial image database is writable by Laravel's existing PHP-FPM user.
$pdo->exec(<<<'SQL'
CREATE TABLE IF NOT EXISTS mailing_subscribers (
    id INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL,
    email VARCHAR(190) NOT NULL UNIQUE,
    subscribed_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
)
SQL);


echo "Environment database initialized with a locked placeholder credential\n";
