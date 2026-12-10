<?php
session_start();
if (!isset($_SESSION['user'])) {
    header('Location: login.php');
}
require __DIR__ . '/header.php';
require __DIR__ . '/nav.php';
?>
<main class="container">
  <h1>Request Log Data</h1>
  <p>We take security very seriously, and keep logs of file access actions. We can set delimiters for your needs!</p>
  <p>Find out which users have been downloading files.</p>
  <form action="logs.php" method="post" class="form">
    <label>File delimiter
      <select name="delim">
        <option value="comma">comma</option>
        <option value="space">space</option>
        <option value="tab">tab</option>
      </select>
    </label>
    <button type="submit">SUBMIT</button>
  </form>
</main>
<?php require __DIR__ . '/footer.php'; ?>
