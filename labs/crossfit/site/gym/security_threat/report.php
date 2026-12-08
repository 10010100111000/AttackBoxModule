<?php
require_once __DIR__ . '/../db.php';
$remote = $_SERVER['REMOTE_ADDR'] ?? '';
if (!in_array($remote, ['127.0.0.1', '::1', '::ffff:127.0.0.1'], true)) {
    http_response_code(403);
    exit('This report is available from the club review network only.');
}

$reports = [];
$rid = (int)($_GET['rid'] ?? 0);
if ($rid > 0) {
    $stmt = $db->prepare('SELECT id, user_agent, ip_address, created_at FROM security_reports WHERE id = ?');
    $stmt->bind_param('i', $rid);
    $stmt->execute();
    $result = $stmt->get_result();
} else {
    $result = $db->query('SELECT id, user_agent, ip_address, created_at FROM security_reports ORDER BY id DESC LIMIT 20');
}
if ($result) {
    while ($row = $result->fetch_assoc()) $reports[] = $row;
}
?>
<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>IronPulse Security Review</title>
<style>body{font:14px Arial,sans-serif;background:#f4f5f2;padding:32px;color:#17232a}table{border-collapse:collapse;width:100%;background:white}th,td{border:1px solid #ccd5cf;padding:12px;text-align:left}th{background:#17232a;color:white}.note{padding:12px;background:#e8efdf;margin-bottom:18px}</style></head>
<body>
<h2>IronPulse — Logged Security Reports</h2>
<div class="note">New reports are opened by the local review workstation.</div>
<table><thead><tr><th>Timestamp</th><th>User Agent</th><th>IP Address</th></tr></thead><tbody>
<?php foreach ($reports as $row): ?>
<tr><td><?= htmlspecialchars($row['created_at'], ENT_QUOTES, 'UTF-8') ?></td><td><?= $row['user_agent'] ?></td><td><?= htmlspecialchars($row['ip_address'], ENT_QUOTES, 'UTF-8') ?></td></tr>
<?php endforeach; ?>
</tbody></table></body></html>
