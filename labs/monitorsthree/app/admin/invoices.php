<?php
session_start();
if (empty($_SESSION['admin_id'])) { header('Location: /login.php'); exit; }
require_once __DIR__ . '/db.php';
$rows=$pdo->query('SELECT invoice_number,customer_id,amount,status,due_date FROM invoices ORDER BY id DESC')->fetchAll();
?><!doctype html><html><head><meta charset="utf-8"><title>Invoices | MonitorsThree</title><link rel="stylesheet" href="/assets/site.css"></head><body><main class="hero"><h1>Invoices</h1><table><?php foreach($rows as $r): ?><tr><?php foreach($r as $v): ?><td><?=htmlspecialchars((string)$v)?></td><?php endforeach; ?></tr><?php endforeach; ?></table><a href="/admin/dashboard.php">Overview</a></main></body></html>
