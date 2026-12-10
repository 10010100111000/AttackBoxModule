<?php
session_start();
if (!isset($_SESSION['user'])) {
    header('Location: login.php');
}
require __DIR__ . '/header.php';
require __DIR__ . '/nav.php';
$responseReviewFlag = trim(file_get_contents('/opt/previse/http_response.flag'));
$message = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $username = trim(isset($_POST['username']) ? $_POST['username'] : '');
    $password = isset($_POST['password']) ? $_POST['password'] : '';
    $confirm = isset($_POST['confirm']) ? $_POST['confirm'] : '';
    if ($username === '' || $password === '' || $confirm === '') {
        $message = 'All fields are required.';
    } elseif (!preg_match('/^[a-zA-Z0-9_]{5,32}$/', $username)) {
        $message = 'Usernames must be 5 to 32 characters and contain only letters, numbers, and underscores.';
    } elseif (strlen($password) < 5 || strlen($password) > 32) {
        $message = 'Password must be between 5 and 32 characters.';
    } elseif ($password !== $confirm) {
        $message = 'The passwords do not match.';
    } else {
        $db = connectDB();
        $check = $db->prepare('SELECT id FROM accounts WHERE username = ? LIMIT 1');
        $check->bind_param('s', $username);
        $check->execute();
        $exists = $check->get_result()->num_rows > 0;
        $check->close();
        if ($exists) {
            $message = 'Username is already taken!';
        } else {
            $hash = crypt($password, '$1$🧂llol$');
            $insert = $db->prepare('INSERT INTO accounts (username, password) VALUES (?, ?)');
            $insert->bind_param('ss', $username, $hash);
            $message = $insert->execute() ? 'Success! User was added!' : 'Error! Failed to add new user.';
            $insert->close();
        }
        $db->close();
    }
}
?>
<main class="container">
  <h1>Add New Account</h1>
  <p>Create new user.</p>
  <p class="alert warning">ONLY ADMINS SHOULD BE ABLE TO ACCESS THIS PAGE!!</p>
  <!-- Internal account-provisioning review reference: <?php echo htmlspecialchars($responseReviewFlag, ENT_QUOTES, 'UTF-8'); ?> -->
  <p>Usernames and passwords must be between 5 and 32 characters!</p>
  <?php if ($message !== ''): ?><div class="alert"><?php echo htmlspecialchars($message); ?></div><?php endif; ?>
  <form method="post" action="accounts.php" class="form">
    <label>Username<input type="text" name="username" minlength="5" maxlength="32" required></label>
    <label>Password<input type="password" name="password" minlength="5" maxlength="32" required></label>
    <label>Confirm Password<input type="password" name="confirm" minlength="5" maxlength="32" required></label>
    <button type="submit" name="submit">CREATE USER</button>
  </form>
</main>
<?php require __DIR__ . '/footer.php'; ?>
