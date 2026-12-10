<?php
session_start();
if (!isset($_SESSION['user'])) {
    header('Location: login.php');
}
require __DIR__ . '/header.php';
require __DIR__ . '/nav.php';
?>
<main class="container">
  <h1>Previse File Hosting</h1>
  <p>Previse File Hosting Service Management.</p>
  <p>Use the navigation above to manage accounts, files, and website status.</p>
</main>
<?php require __DIR__ . '/footer.php'; ?>
