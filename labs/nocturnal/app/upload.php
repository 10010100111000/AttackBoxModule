<?php
require_once __DIR__ . '/ui.php';
$user = require_login();
$message = isset($_GET['deleted']) ? 'Document removed from your workspace.' : '';
$isError = false;

// Each user can manage only their own database records. The deliberately
// vulnerable public file-view route remains independent and unchanged.
if (empty($_SESSION['file_csrf'])) {
    $_SESSION['file_csrf'] = bin2hex(random_bytes(16));
}
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    if (!isset($_FILES['document'])) {
        $message = (int)($_SERVER['CONTENT_LENGTH'] ?? 0) > 24 * 1024 * 1024
            ? 'Document too large. The limit is 24 MB.'
            : 'Choose a document to upload.';
        $isError = true;
    } elseif (in_array($_FILES['document']['error'], [UPLOAD_ERR_INI_SIZE, UPLOAD_ERR_FORM_SIZE], true)
              || (int)($_FILES['document']['size'] ?? 0) > 24 * 1024 * 1024) {
        $message = 'Document too large. The limit is 24 MB.';
        $isError = true;
    } elseif ($_FILES['document']['error'] !== UPLOAD_ERR_OK) {
        $message = 'Document upload failed. Please try again.';
        $isError = true;
    } else {
        $filename = basename((string)$_FILES['document']['name']);
        $extension = strtolower(pathinfo($filename, PATHINFO_EXTENSION));
        $allowed = ['pdf', 'doc', 'docx', 'xls', 'xlsx', 'odt'];
        if (!in_array($extension, $allowed, true) || $filename === '' || strlen($filename) > 180) {
            $message = 'Unsupported document type or filename.';
            $isError = true;
        } else {
            $root = nocturnal_env()['UPLOAD_ROOT'] ?? NOCTURNAL_ROOT . '/uploads';
            $directory = $root . '/' . $user['username'];
            if (!is_dir($directory)) mkdir($directory, 0750, true);
            $destination = $directory . '/' . $filename;
            if (move_uploaded_file($_FILES['document']['tmp_name'], $destination)) {
                $lookup = db()->prepare('SELECT id FROM files WHERE user_id = ? AND filename = ? ORDER BY id DESC LIMIT 1');
                $lookup->execute([$user['id'], $filename]);
                $existing = $lookup->fetch();
                if ($existing) {
                    // Replacing a file must not produce duplicate dashboard rows.
                    $stmt = db()->prepare('UPDATE files SET stored_path = ?, uploaded_at = CURRENT_TIMESTAMP WHERE id = ? AND user_id = ?');
                    $stmt->execute([$destination, $existing['id'], $user['id']]);
                    $cleanup = db()->prepare('DELETE FROM files WHERE user_id = ? AND filename = ? AND id <> ?');
                    $cleanup->execute([$user['id'], $filename, $existing['id']]);
                    $message = 'Upload complete. Existing document replaced.';
                } else {
                    $stmt = db()->prepare('INSERT INTO files(user_id,filename,stored_path) VALUES(?,?,?)');
                    $stmt->execute([$user['id'], $filename, $destination]);
                    $message = 'Upload complete.';
                }
            } else {
                $message = 'Upload failed.';
                $isError = true;
            }
        }
    }
}

$stmt = db()->prepare('SELECT id, filename, stored_path, uploaded_at FROM files WHERE user_id = ? ORDER BY uploaded_at DESC, id DESC');
$stmt->execute([$user['id']]);
$files = [];
foreach ($stmt->fetchAll() as $file) {
    if (!is_file($file['stored_path'])) continue;
    $file['bytes'] = filesize($file['stored_path']);
    $files[] = $file;
}
site_head('My files', $user, 'files');
?>
<div class="page-heading">
 <div><span class="eyebrow">MY WORKSPACE</span><h1>Document library</h1><p>Manage the reports and office documents in your workspace.</p></div>
 <div class="mini-stat"><?= count($files) ?> document<?= count($files) === 1 ? '' : 's' ?></div>
</div>
<section class="page-panel">
  <h2>Upload a document</h2><p>Accepted formats: PDF, Word, Excel, and OpenDocument text. Files may be up to 24 MB.</p>
  <?php if ($message): ?><p class="notice <?= $isError ? 'error' : 'success' ?>" role="status"><?= h($message) ?></p><?php endif; ?>
  <form method="post" enctype="multipart/form-data">
    <div class="form-field"><label for="document">Choose a file</label><input id="document" type="file" name="document" accept=".pdf,.doc,.docx,.xls,.xlsx,.odt" required></div>
    <button type="submit">Upload document</button>
  </form>
</section>
<section class="page-panel">
  <div class="top-tools"><div><h2>Your files</h2><p>Uploaded documents can be opened or removed below.</p></div>
  <?php if ($files): ?><label for="file-search" class="helper">Filter documents <input class="search-input" id="file-search" type="search" placeholder="Find a document"></label><?php endif; ?>
  </div>
  <?php if (!$files): ?>
  <div class="empty-state">No documents uploaded yet. Choose a file above to get started.</div>
  <?php else: ?>
  <table class="document-table">
   <thead><tr><th>Document</th><th>Size</th><th>Uploaded</th><th>Actions</th></tr></thead>
   <tbody>
   <?php foreach ($files as $file): ?>
   <tr class="document-row" data-file="<?= h(strtolower($file['filename'])) ?>">
    <td><span class="doc-name"><span class="doc-icon"><?= h(strtoupper(pathinfo($file['filename'], PATHINFO_EXTENSION))) ?></span>
    <a href="/view.php?username=<?= rawurlencode($user['username']) ?>&amp;file=<?= rawurlencode($file['filename']) ?>"><?= h($file['filename']) ?></a></span></td>
    <td><?= number_format($file['bytes'] / 1024, 1) ?> KB</td>
    <td><?= h($file['uploaded_at']) ?></td>
    <td><div class="doc-actions">
      <a href="/view.php?username=<?= rawurlencode($user['username']) ?>&amp;file=<?= rawurlencode($file['filename']) ?>">Open</a>
      <form method="post" action="/delete.php" class="inline-form">
        <input type="hidden" name="id" value="<?= (int)$file['id'] ?>">
        <input type="hidden" name="token" value="<?= h($_SESSION['file_csrf']) ?>">
        <button class="button-danger" type="submit" onclick="return confirm('Remove this document from your workspace?')">Delete</button>
      </form>
    </div></td>
   </tr>
   <?php endforeach; ?>
   </tbody>
  </table>
  <p id="filter-count" class="helper" aria-live="polite"></p>
  <?php endif; ?>
</section>
<script>
const search = document.getElementById('file-search');
if (search) {
  const rows = [...document.querySelectorAll('.document-row')];
  const summary = document.getElementById('filter-count');
  search.addEventListener('input', () => {
    const term = search.value.trim().toLowerCase();
    let shown = 0;
    for (const row of rows) {
      const visible = row.dataset.file.includes(term);
      row.hidden = !visible;
      if (visible) shown++;
    }
    summary.textContent = term ? shown + ' matching documents' : '';
  });
}
</script>
<?php site_foot(); ?>
