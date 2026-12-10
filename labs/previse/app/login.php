<?php
session_start();
require_once __DIR__ . '/config.php';
if (isset($_SESSION['user'])) {
    header('Location: index.php');
}
$error = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $username = trim(isset($_POST['username']) ? $_POST['username'] : '');
    $password = isset($_POST['password']) ? $_POST['password'] : '';
    if ($username === '' || $password === '') {
        $error = 'Invalid Username or Password';
    } else {
        $db = connectDB();
        $stmt = $db->prepare('SELECT username, password FROM accounts WHERE username = ? LIMIT 1');
        $stmt->bind_param('s', $username);
        $stmt->execute();
        $result = $stmt->get_result();
        $row = $result->fetch_assoc();
        if ($row && crypt($password, '$1$🧂llol$') === $row['password']) {
            session_regenerate_id(true);
            $_SESSION['user'] = $row['username'];
            header('Location: index.php');
            exit;
        }
        $error = 'Invalid Username or Password';
        $stmt->close();
        $db->close();
    }
}
require __DIR__ . '/header.php';
?>
<main class="login-panel">
  <h1>Previse File Storage</h1>
  <h2>Login</h2>
  <?php if ($error !== ''): ?><div class="alert error"><?php echo htmlspecialchars($error); ?></div><?php endif; ?>
  <form action="login.php" method="post">
    <label>Username<input type="text" name="username" autocomplete="username" required></label>
    <label>Password<input type="password" name="password" autocomplete="current-password" required></label>
    <button type="submit">LOG IN</button>
  </form>
</main>
<?php require __DIR__ . '/footer.php'; ?>
