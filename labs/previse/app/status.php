<?php
session_start();
if (!isset($_SESSION['user'])) {
    header('Location: login.php');
}
require __DIR__ . '/header.php';
require __DIR__ . '/nav.php';
$db = connectDB();
$users = $db->query('SELECT id FROM accounts');
$files = $db->query('SELECT id FROM files');
$userCount = $users->num_rows;
$fileCount = $files->num_rows;
?>
<main class="container">
  <h1>Website Status</h1>
  <div class="status-ok">MySQL server is online and connected!</div>
  <p>There are <strong><?php echo $userCount; ?></strong> registered admins</p>
  <p>There are <strong><?php echo $fileCount; ?></strong> uploaded files</p>
</main>
<?php $users->free(); $files->free(); $db->close(); require __DIR__ . '/footer.php'; ?>
