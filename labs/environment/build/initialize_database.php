<?php

declare(strict_types=1);

$database = $argv[1] ?? '/var/www/app/database/database.sqlite';
$directory = dirname($database);
$password = getenv('HISH_PASSWORD');
$hashPath = getenv('HISH_PASSWORD_HASH_PATH') ?: '/out/hish-password.hash';

if (!is_string($password) || $password === '') {
    throw new RuntimeException('HISH_PASSWORD must be provided by the image build stage');
}

if (!is_dir($directory) && !mkdir($directory, 0775, true) && !is_dir($directory)) {
    throw new RuntimeException("Unable to create database directory: {$directory}");
}

$hashDirectory = dirname($hashPath);
if (!is_dir($hashDirectory) && !mkdir($hashDirectory, 0700, true) && !is_dir($hashDirectory)) {
    throw new RuntimeException("Unable to create password-hash directory: {$hashDirectory}");
}

$passwordHash = password_hash($password, PASSWORD_BCRYPT, ['cost' => 12]);
if ($passwordHash === false || file_put_contents($hashPath, $passwordHash . "\n", LOCK_EX) === false) {
    throw new RuntimeException('Unable to create the Hish password hash');
}
chmod($hashPath, 0600);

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

echo "Environment database and Hish password hash initialized\n";
