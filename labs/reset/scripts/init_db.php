<?php
declare(strict_types=1);
$dbPath = '/var/www/html/private_34eee5d2/db.sqlite';
$db = new SQLite3($dbPath, SQLITE3_OPEN_READWRITE | SQLITE3_OPEN_CREATE);
$db->enableExceptions(true);
$db->exec('PRAGMA journal_mode=DELETE');
$db->exec('CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT NOT NULL UNIQUE, password_hash TEXT NOT NULL, is_admin INTEGER DEFAULT 0)');
$initialPassword = bin2hex(random_bytes(16));
$stmt = $db->prepare('INSERT OR IGNORE INTO users (username, password_hash, is_admin) VALUES (:username, :password_hash, 1)');
$stmt->bindValue(':username', 'admin', SQLITE3_TEXT);
$stmt->bindValue(':password_hash', sha1($initialPassword), SQLITE3_TEXT);
$stmt->execute();
$db->close();
chmod($dbPath, 0666);
