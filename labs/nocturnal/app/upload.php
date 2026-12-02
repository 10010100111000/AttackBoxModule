<?php
require_once __DIR__ . '/bootstrap.php';
$user = require_login();
$message = '';

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    if (!isset($_FILES['document']) || $_FILES['document']['error'] !== UPLOAD_ERR_OK) {
        $message = 'Choose a document to upload.';
    } else {
        $filename = basename((string)$_FILES['document']['name']);
        $extension = strtolower(pathinfo($filename, PATHINFO_EXTENSION));
        $allowed = ['pdf', 'doc', 'docx', 'xls', 'xlsx', 'odt'];
        if (!in_array($extension, $allowed, true)) {
            $message = 'Unsupported document type.';
        } else {
            $root = nocturnal_env()['UPLOAD_ROOT'] ?? NOCTURNAL_ROOT . '/uploads';
            $directory = $root . '/' . $user['username'];
            if (!is_dir($directory)) mkdir($directory, 0750, true);
            $destination = $directory . '/' . $filename;
            if (move_uploaded_file($_FILES['document']['tmp_name'], $destination)) {
                $stmt = db()->prepare('INSERT INTO files(user_id,filename,stored_path) VALUES(?,?,?)');
                $stmt->execute([$user['id'], $filename, $destination]);
                $message = 'Upload complete.';
            } else {
                $message = 'Upload failed.';
            }
        }
    }
}

$stmt = db()->prepare('SELECT filename FROM files WHERE user_id = ? ORDER BY id DESC');
$stmt->execute([$user['id']]);
$files = $stmt->fetchAll();
?>
<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Upload</title></head><body>
<h1>Upload a document</h1><p><?= h($message) ?></p>
<form method="post" enctype="multipart/form-data"><input type="file" name="document" required><button type="submit">Upload</button></form>
<h2>Your files</h2><ul><?php foreach ($files as $file): ?>
<li><a href="/view.php?username=<?= rawurlencode($user['username']) ?>&amp;file=<?= rawurlencode($file['filename']) ?>"><?= h($file['filename']) ?></a></li>
<?php endforeach; ?></ul><p><a href="/">Home</a></p></body></html>
