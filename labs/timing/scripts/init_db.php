<?php
$pdo = new PDO('mysql:host=localhost;charset=utf8mb4', 'root', '4_V3Ry_l0000n9_p422w0rd', [
    PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
]);

$pdo->exec('CREATE DATABASE IF NOT EXISTS app CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci');
$pdo->exec('USE app');

$pdo->exec('
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(64) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    lastName VARCHAR(128) NOT NULL,
    firstName VARCHAR(128) NOT NULL,
    email VARCHAR(128) NOT NULL,
    role INT NOT NULL DEFAULT 0,
    company VARCHAR(128) NOT NULL
)');

$seedUsers = [
    [
        'username' => 'admin',
        'password' => '$2y$10$.F1CgtfTl0ax17EOhCplOuRZOqLmv9nvptbYeR4jXi6Mo8wJWfPXS',
        'lastName' => 'User',
        'firstName' => 'Admin',
        'email' => 'admin@timing.htb',
        'role' => 1,
        'company' => 'Timing Corp',
    ],
    [
        'username' => 'aaron',
        'password' => '$2y$10$za6e5lcJUAQkq1KcP.D1xuelbI3u6KfSIk2IMemUEXpBvf3NaXX7C',
        'lastName' => 'Smith',
        'firstName' => 'Aaron',
        'email' => 'aaron@timing.htb',
        'role' => 0,
        'company' => 'Timing Corp',
    ],
];

$stmt = $pdo->prepare('
    INSERT INTO users (username, password, lastName, firstName, email, role, company)
    VALUES (:username, :password, :lastName, :firstName, :email, :role, :company)
    ON DUPLICATE KEY UPDATE username = VALUES(username)
');

foreach ($seedUsers as $user) {
    $stmt->execute($user);
}
