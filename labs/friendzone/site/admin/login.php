<?php
$error = "";
$logged_in = false;
if ($_SERVER["REQUEST_METHOD"] === "POST") {
    $user = $_POST["username"] ?? "";
    $pass = $_POST["password"] ?? "";
    if ($user === "admin" && $pass === "WORKWORKHhallelujah@#") {
        setcookie("FriendZoneAuth", "e7749d0f4b4da5d03e6e9196fd1d18f1", time() + 3600, "/");
        $logged_in = true;
    } else {
        $error = "Invalid username or password!";
    }
}
?>
<!DOCTYPE html>
<html>
<head>
  <title>FriendZone Admin</title>
</head>
<body>
  <center>
    <h2>FriendZone Admin Login</h2>
    <?php if ($logged_in): ?>
      <p>Login successful! Visit <a href="/dashboard.php">/dashboard.php</a></p>
    <?php else: ?>
      <?php if ($error !== "") { echo "<p>" . htmlspecialchars($error) . "</p>"; } ?>
      <form method="POST" action="/login.php">
        Username: <input type="text" name="username" required><br><br>
        Password: <input type="password" name="password" required><br><br>
        <input type="submit" value="Login">
      </form>
    <?php endif; ?>
  </center>
</body>
</html>
