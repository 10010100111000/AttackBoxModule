<?php
require_once __DIR__ . '/bootstrap.php';
$user = current_user();
?>
<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><title>Nocturnal File Share</title></head>
<body>
<h1>Nocturnal File Share</h1>
<p>Private document sharing for the Nocturnal team.</p>
<?php if ($user): ?>
<p>Signed in as <?= h($user['username']) ?>.</p>
<p><a href="/upload.php">Upload a document</a> · <a href="/logout.php">Sign out</a></p>
<?php else: ?>
<p><a href="/register.php">Create account</a> · <a href="/login.php">Sign in</a></p>
<?php endif; ?>
<p><a href="/about.php">About</a></p>
</body>
</html>
