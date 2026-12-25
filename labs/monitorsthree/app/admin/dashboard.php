<?php
session_start();
if (empty($_SESSION['admin_id'])) { header('Location: /login.php'); exit; }
require_once __DIR__ . '/db.php';
$users = $pdo->query('SELECT id,name,username,email,position,salary FROM users ORDER BY id')->fetchAll();
?><!doctype html><html lang="en"><head><meta charset="utf-8"><title>Operations Console</title><link rel="stylesheet" href="/assets/site.css"></head><body><main class="hero"><h1>Operations Console</h1><p>Welcome, <?=htmlspecialchars($_SESSION['admin_name'] ?? 'User')?></p><nav><a href='/admin/users.php'>Users</a> · <a href='/admin/customers.php'>Customers</a> · <a href='/admin/invoices.php'>Invoices</a> · <a href='/admin/tasks.php'>Tasks</a> · <a href='/admin/changelog.php'>Changelog</a></nav><h2>Users</h2><table><?php foreach($users as $u): ?><tr><td><?=htmlspecialchars($u['name'])?></td><td><?=htmlspecialchars($u['username'])?></td><td><?=htmlspecialchars($u['email'])?></td><td><?=htmlspecialchars($u['position'])?></td></tr><?php endforeach; ?></table><a href="/logout.php">Sign out</a></main></body></html>
