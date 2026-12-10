<?php
$db = new mysqli('localhost', 'root', 'previse-training-db-2026', '');
if ($db->connect_error) {
    fwrite(STDERR, $db->connect_error . PHP_EOL);
    exit(1);
}
$db->query("CREATE DATABASE IF NOT EXISTS previse CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci");
$db->select_db('previse');
$db->query("CREATE TABLE IF NOT EXISTS accounts (
    id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(32) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB");
$db->query("CREATE TABLE IF NOT EXISTS files (
    id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    size INT NOT NULL,
    data LONGBLOB NOT NULL,
    user VARCHAR(32) NOT NULL,
    upload_time TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    protected TINYINT(1) NOT NULL DEFAULT 0
) ENGINE=InnoDB");
$seedHash = crypt('PreviseTrainingUser2026!', '$1$🧂llol
$seed = $db->prepare('INSERT IGNORE INTO accounts (id, username, password) VALUES (1, ?, ?)');
$username = 'm4lwhere';
$seed->bind_param('ss', $username, $seedHash);
$seed->execute();
$seed->close();
$archive = file_get_contents('/opt/previse/siteBackup.zip');
$name = 'siteBackup.zip';
$size = strlen($archive);
$user = 'm4lwhere';
$protected = 1;
$check = $db->prepare('SELECT id FROM files WHERE name = ? AND protected = 1 LIMIT 1');
$check->bind_param('s', $name);
$check->execute();
$exists = $check->get_result()->num_rows > 0;
$check->close();
if (!$exists) {
    $insert = $db->prepare('INSERT INTO files (name, size, data, user, protected) VALUES (?, ?, ?, ?, ?)');
    $insert->bind_param('sissi', $name, $size, $archive, $user, $protected);
    $insert->execute();
    $insert->close();
}
$db->close();
);
$seed = $db->prepare('INSERT IGNORE INTO accounts (id, username, password) VALUES (1, ?, ?)');
$username = 'm4lwhere';
$seed->bind_param('ss', $username, $seedHash);
$seed->execute();
$seed->close();
$archive = file_get_contents('/opt/previse/siteBackup.zip');
$name = 'siteBackup.zip';
$size = strlen($archive);
$user = 'm4lwhere';
$protected = 1;
$check = $db->prepare('SELECT id FROM files WHERE name = ? AND protected = 1 LIMIT 1');
$check->bind_param('s', $name);
$check->execute();
$exists = $check->get_result()->num_rows > 0;
$check->close();
if (!$exists) {
    $insert = $db->prepare('INSERT INTO files (name, size, data, user, protected) VALUES (?, ?, ?, ?, ?)');
    $insert->bind_param('sissi', $name, $size, $archive, $user, $protected);
    $insert->execute();
    $insert->close();
}
$db->close();
