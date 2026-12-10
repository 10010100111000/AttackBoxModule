<?php
require_once __DIR__ . '/auth.php';
require_login();
$name = basename((string)($_GET['name'] ?? ''));
$path = __DIR__ . '/files/' . $name;
if ($name === '' || !is_file($path)) {
    http_response_code(404);
    $name = 'Delivery not found';
    $size = null;
    $modified = null;
} else {
    $size = filesize($path);
    $modified = filemtime($path);
}
?><!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>File review</title><link rel="stylesheet" href="/styles.css"></head><body><header><a class="brand" href="/dashboard.php">VariaType / Validation</a><nav><a href="/dashboard.php">Overview</a><a href="/files.php">Files</a><a href="/logout.php">Sign out</a></nav></header><main class="portal-main"><p class="eyebrow">FILE REVIEW</p><h1><?= htmlspecialchars($name, ENT_QUOTES) ?></h1><?php if ($size !== null): ?><section class="panel"><p>File size: <?= number_format($size / 1024, 1) ?> KB</p><p>Last updated: <?= date('Y-m-d H:i', $modified) ?></p><a href="/download.php?f=<?= rawurlencode($name) ?>">Download delivery</a></section><?php else: ?><p class="muted">This delivery is no longer available in the active queue.</p><?php endif; ?><p><a href="/files.php">Return to deliveries</a></p></main></body></html>