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
<html>
<head>
  <title>FriendZone Portal Admin</title>
</head>
<body>
  <center>
    <h2>Login</h2>
    <?php if ($message !== "") { echo "<p>" . htmlspecialchars($message) . "</p>"; } ?>
    <form method="POST" action="/login.php">
      Username: <input type="text" name="username" required><br><br>
      Password: <input type="password" name="password" required><br><br>
      <input type="submit" value="Login">
    </form>
  </center>
</body>
</html>
