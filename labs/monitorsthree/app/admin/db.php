<?php
$pdo = new PDO(
    'mysql:host=127.0.0.1;dbname=monitorsthree_db;charset=utf8mb4',
    'app_user',
    'php_app_password',
    [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION, PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC]
);
