<?php
if (!isset($pageTitle)) { $pageTitle = 'Magic'; }
?>
<!DOCTYPE HTML>
<html lang="en">
<head>
    <title><?= htmlspecialchars($pageTitle, ENT_QUOTES, 'UTF-8') ?></title>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1, user-scalable=no" />
    <meta name="description" content="Magic photographic archive." />
    <link rel="stylesheet" href="assets/css/main.css" />
    <link rel="stylesheet" href="assets/css/magic.css" />
</head>
<body class="is-preload">
<div id="wrapper">
    <header id="header">
        <div class="inner">
            <a href="index.php" class="logo">
                <span class="symbol"><img src="assets/images/logo.svg" alt="" /></span>
                <span class="title">Magic</span>
            </a>
            <nav aria-label="Primary navigation">
                <ul><li><a href="login.php">Member login</a></li></ul>
            </nav>
        </div>
    </header>
    <div id="main">
        <div class="inner">
