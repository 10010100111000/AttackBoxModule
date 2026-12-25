<?php
session_start();
if (!isset($_SESSION['admin'])) { header('Location: index.php'); exit; }
define('ALLOWED_BASE_DIR', '/var/log');
function isValidFile($filePath) {
 $realPath = realpath($filePath);
 return $realPath && strpos($realPath, ALLOWED_BASE_DIR) === 0;
}
$logs = [];
if ($_SERVER['REQUEST_METHOD'] == 'POST') {
 $file = $_POST['file'];
 if (isValidFile($file)) {
  if (is_readable($file)) { ob_start(); include($file); $logs = explode("\n", ob_get_clean()); }
  else { $logs = ["Cannot read $file"]; }
 } else { http_response_code(400); $logs = ["Invalid file path"]; }
}
$webFlag = trim((string)@file_get_contents('/opt/reset/web-flag.txt'));
?>
<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Admin Dashboard</title><link rel="stylesheet" href="assets/app.css"></head><body>
<main class="dashboard-card"><header class="dashboard-header">Admin Dashboard</header><section class="dashboard-body">
<form method="post" action="dashboard.php"><label for="file">Select Log File</label><select id="file" name="file"><option value="/var/log/syslog">syslog</option><option value="/var/log/auth.log">auth.log</option></select><button class="primary-button" type="submit">View Logs</button></form>
<section class="log-panel"><h2>Log Contents</h2><pre><?= htmlspecialchars(implode("\n", $logs), ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8') ?></pre></section>
<section class="handover-panel"><h2>Maintenance Reference</h2><p>Record this reference before the maintenance window closes.</p><code><?= htmlspecialchars($webFlag, ENT_QUOTES, 'UTF-8') ?></code></section></section>
<footer class="dashboard-footer">Logged in as: <strong><?= htmlspecialchars((string)($_SESSION['username'] ?? 'admin'), ENT_QUOTES, 'UTF-8') ?></strong></footer></main></body></html>
