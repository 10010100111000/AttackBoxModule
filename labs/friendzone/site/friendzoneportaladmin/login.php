<?php
$message = "";
if ($_SERVER["REQUEST_METHOD"] === "POST") {
    $user = $_POST["username"] ?? "";
    $pass = $_POST["password"] ?? "";
    if ($user === "admin" && $pass === "WORKWORKHhallelujah@#") {
        $message = "Admin page is not developed yet !!! check for another one";
    } else {
        $message = "Wrong credentials!";
    }
}
?>
<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8"><title>FriendZone Portal Admin</title></head>
<body style="font-family: Arial, sans-serif; margin: 50px;">
  <h2>Portal Admin Login</h2>
  <?php if ($message !== "") { echo "<p><b>" . htmlspecialchars($message) . "</b></p>"; } ?>
  <form method="POST" action="/login.php">
    <label>Username: <input type="text" name="username" required></label><br><br>
    <label>Password: <input type="password" name="password" required></label><br><br>
    <button type="submit">Login</button>
  </form>
</body>
</html>
