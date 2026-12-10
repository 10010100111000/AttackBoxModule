<?php
require_once __DIR__ . '/auth.php';
require_login();
$directory = __DIR__ . '/files';
$files = [];
foreach (scandir($directory) as $entry) {
    if ($entry === '.' || $entry === '..') {
        continue;
    }
    $fullPath = $directory . '/' . $entry;
    if (is_file($fullPath) && preg_match('/\.(ttf|otf|woff2?|zip|tar|gz)$/i', $entry)) {
        $files[] = [
            'name' => $entry,
            'size' => filesize($fullPath),
            'modified' => filemtime($fullPath),
        ];
    }
}
usort($files, fn($a, $b) => $b['modified'] <=> $a['modified']);
?>
<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Project deliveries</title><link rel="stylesheet" href="/styles.css"></head>
<body>
<header><a class="brand" href="/dashboard.php">VariaType / Validation</a><nav><a href="/dashboard.php">Overview</a><a href="/files.php">Files</a><a href="/logout.php">Sign out</a></nav></header>
<main class="portal-main">
  <p class="eyebrow">CLIENT WORKSPACE</p>
  <h1>Project deliveries</h1>
  <p class="muted">Generated font packages and validation submissions.</p>
  <section class="panel">
    <?php if (!$files): ?>
      <p>No delivery files are currently waiting for review.</p>
    <?php else: ?>
      <table><thead><tr><th>File</th><th>Size</th><th>Updated</th><th>Actions</th></tr></thead><tbody>
      <?php foreach ($files as $file): ?>
        <tr>
          <td><?= htmlspecialchars($file['name'], ENT_QUOTES) ?></td>
          <td><?= number_format($file['size'] / 1024, 1) ?> KB</td>
          <td><?= date('Y-m-d H:i', $file['modified']) ?></td>
          <td><a href="/view.php?name=<?= rawurlencode($file['name']) ?>">View</a> · <a href="/download.php?f=<?= rawurlencode($file['name']) ?>">Download</a></td>
        </tr>
      <?php endforeach; ?>
      </tbody></table>
    <?php endif; ?>
  </section>
</main>
</body>
</html>
