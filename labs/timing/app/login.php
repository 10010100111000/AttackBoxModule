<?php
include "header.php";

function createTimeChannel() {
    sleep(1);
}

include "db_conn.php";

if (isset($_SESSION['userid'])) {
    header('Location: ./index.php');
    die();
}

$errorMessage = "";
if (isset($_GET['login'])) {
    $username = $_POST['user'] ?? '';
    $password = $_POST['password'] ?? '';

    $statement = $pdo->prepare("SELECT * FROM users WHERE username = :username");
    $result = $statement->execute(array('username' => $username));
    $user = $statement->fetch();

    if ($user !== false) {
        createTimeChannel();
        if (password_verify($password, $user['password'])) {
            $_SESSION['userid'] = $user['id'];
            $_SESSION['role'] = $user['role'];
            header('Location: ./index.php');
            return;
        }
    }
    $errorMessage = "Invalid username or password entered";
}
?>
<div class="login-container">
  <div class="login-card">
    <div class="login-avatar">
      <img src="./images/user-icon.png" width="100" height="100" alt="User Icon">
    </div>
    <h2 class="text-center">Sign In</h2>
    <?php if ($errorMessage !== ""): ?>
      <div class="alert alert-danger" role="alert"><?php echo htmlspecialchars($errorMessage, ENT_QUOTES, 'UTF-8'); ?></div>
    <?php endif; ?>
    <form action="login.php?login=true" method="post">
      <div class="form-group">
        <label for="user">Username</label>
        <input type="text" id="user" name="user" class="form-control" required autofocus>
      </div>
      <div class="form-group">
        <label for="password">Password</label>
        <input type="password" id="password" name="password" class="form-control" required>
      </div>
      <button type="submit" class="btn btn-primary btn-block">Login</button>
    </form>
  </div>
</div>
<?php include "footer.php"; ?>
