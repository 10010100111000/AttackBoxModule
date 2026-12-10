<nav class="nav">
  <a href="/index.php">HOME</a>
  <a href="/accounts.php">ACCOUNTS</a>
  <a href="/files.php">FILES</a>
  <a href="/status.php">MANAGEMENT MENU</a>
  <a href="/file_logs.php">LOG DATA</a>
  <span class="nav-user"><?php echo htmlspecialchars(isset($_SESSION['user']) ? $_SESSION['user'] : ''); ?></span>
  <a href="/logout.php">LOG OUT</a>
</nav>
