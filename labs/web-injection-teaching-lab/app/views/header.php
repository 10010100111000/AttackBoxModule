<?php
$pageTitle = isset($pageTitle) ? $pageTitle : 'Northstar Supply';
?>
<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title><?= lab_e($pageTitle) ?> · Northstar Supply</title>
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@tabler/core@1.8.5/dist/css/tabler.min.css">
    <link rel="stylesheet" href="/assets/app.css">
</head>
<body>
<header class="navbar navbar-expand-md navbar-light d-print-none">
    <div class="container-xl">
        <a class="navbar-brand navbar-brand-autodark" href="/">
            <span class="brand-mark">N</span>
            <span>Northstar Supply</span>
        </a>
        <div class="navbar-nav flex-row order-md-last">
            <a class="nav-link" href="/coupon.php">Promotions</a>
            <a class="nav-link" href="/documents.php">Documents</a>
            <a class="nav-link" href="/help.php">Help</a>
            <a class="nav-link" href="/admin/products.php">Catalog Admin</a>
        </div>
    </div>
</header>
<div class="page-wrapper">
    <div class="page-header d-print-none">
        <div class="container-xl">
            <div class="page-pretitle">Northstar Supply · Business Catalog</div>
            <h2 class="page-title"><?= lab_e($pageTitle) ?></h2>
        </div>
    </div>
    <div class="page-body">
        <div class="container-xl">
