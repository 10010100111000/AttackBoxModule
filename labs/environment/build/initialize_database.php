<?php

declare(strict_types=1);

$database = $argv[1] ?? '/var/www/app/database/database.sqlite';
$directory = dirname($database);

if (!is_dir($directory) && !mkdir($directory, 0775, true) && !is_dir($directory)) {
    throw new RuntimeException("Unable to create database directory: {$directory}");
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
    created_at DATETIME NULL,
    updated_at DATETIME NULL
)
SQL);

$password = password_hash('marineSPm@ster!!', PASSWORD_BCRYPT, ['cost' => 12]);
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
    'password' => $password,
]);

echo "Environment database initialized\n";
