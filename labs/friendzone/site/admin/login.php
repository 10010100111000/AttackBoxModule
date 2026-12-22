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
<html lang="en">
<head><meta charset="utf-8"><title>FriendZone Admin Login</title></head>
<body style="font-family: Arial, sans-serif; margin: 50px;">
  <h2>FriendZone Admin Panel</h2>
  <?php if ($logged_in): ?>
    <p>Login successful! Visit <a href="/dashboard.php">/dashboard.php</a></p>
  <?php else: ?>
    <?php if ($error !== "") { echo "<p style='color:red;'>" . htmlspecialchars($error) . "</p>"; } ?>
    <form method="POST" action="/login.php">
      <label>Username: <input type="text" name="username" required></label><br><br>
      <label>Password: <input type="password" name="password" required></label><br><br>
      <button type="submit">Login</button>
    </form>
  <?php endif; ?>
</body>
</html>
