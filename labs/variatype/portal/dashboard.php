<?php
require_once __DIR__ . '/auth.php';
require_login();

$directory = __DIR__ . '/files';
$deliveries = [];
$pending = [];
foreach (scandir($directory) as $entry) {
    if ($entry === '.' || $entry === '..') {
        continue;
    }
    $path = $directory . '/' . $entry;
    if (!is_file($path) || !preg_match('/\.(ttf|otf|woff2?|zip|tar|gz)$/i', $entry)) {
        continue;
    }
    if (preg_match('/^client-/i', $entry) || $entry === 'validation-job.zip') {
        $pending[] = $entry;
    } else {
        $deliveries[] = $entry;
    }
}
usort($deliveries, fn($a, $b) => filemtime($directory . '/' . $b) <=> filemtime($directory . '/' . $a));
$latest = $deliveries[0] ?? null;
?><!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Validation dashboard</title><link rel="stylesheet" href="/styles.css"></head><body><header><a class="brand" href="/dashboard.php">VariaType / Validation</a><nav><a href="/dashboard.php">Overview</a><a href="/files.php">Files</a><a href="/logout.php">Sign out</a></nav></header><main class="portal-main"><p class="eyebrow">CLIENT WORKSPACE</p><h1>Welcome, <?= htmlspecialchars($_SESSION['user'], ENT_QUOTES) ?></h1><p class="muted">Review font packages and validation activity.</p><section class="metrics"><article><strong><?= count($deliveries) ?></strong><span>Available deliveries</span></article><article><strong><?= count($pending) ?></strong><span>Pending validation</span></article></section><section class="panel"><h2>Latest delivery</h2><?php if ($latest !== null): ?><p><?= htmlspecialchars($latest, ENT_QUOTES) ?></p><p class="muted">Updated <?= date('Y-m-d H:i', filemtime($directory . '/' . $latest)) ?></p><?php else: ?><p>No completed deliveries are currently available.</p><?php endif; ?><a href="/files.php">Browse delivery files</a></section></main></body></html>