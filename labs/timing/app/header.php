<?php
if (session_status() === PHP_SESSION_NONE) {
    session_start();
}
$currentScript = basename($_SERVER['SCRIPT_NAME'] ?? '');
if ($currentScript !== 'login.php' && !isset($_SESSION['userid'])) {
    header('Location: ./login.php');
    die();
}
?><!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Simple WebApp</title>
  <link rel="stylesheet" href="./css/style.css">
</head>
<body>
<?php if (isset($_SESSION['userid'])): ?>
<nav class="navbar">
  <a class="navbar-brand" href="./index.php">Simple WebApp</a>
  <div class="navbar-nav">
    <a class="nav-link" href="./index.php">Home</a>
    <a class="nav-link" href="./profile.php">Edit profile</a>
    <?php if (isset($_SESSION['role']) && (int)$_SESSION['role'] === 1): ?>
      <a class="nav-link" href="./upload.php">Admin panel</a>
    <?php endif; ?>
    <a class="nav-link" href="./logout.php">Logout</a>
  </div>
</nav>
<?php endif; ?>
<div class="main-wrapper">
