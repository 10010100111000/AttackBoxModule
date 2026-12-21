<?php
include_once "header.php";
include_once "db_conn.php";

$statement = $pdo->prepare("SELECT * FROM users WHERE id = :id");
$statement->execute(array('id' => $_SESSION['userid']));
$user = $statement->fetch(PDO::FETCH_ASSOC);
?>
<div class="container">
  <div id="profile-alert" class="alert alert-success" style="display:none;"></div>
  <div class="card">
    <h2>Edit Profile</h2>
    <form id="profile-form" action="./profile_update.php" method="post">
      <div class="form-group">
        <label for="firstName">First Name</label>
        <input type="text" id="firstName" name="firstName" class="form-control" value="<?php echo htmlspecialchars((string)($user['firstName'] ?? ''), ENT_QUOTES, 'UTF-8'); ?>" required>
      </div>
      <div class="form-group">
        <label for="lastName">Last Name</label>
        <input type="text" id="lastName" name="lastName" class="form-control" value="<?php echo htmlspecialchars((string)($user['lastName'] ?? ''), ENT_QUOTES, 'UTF-8'); ?>" required>
      </div>
      <div class="form-group">
        <label for="email">Email</label>
        <input type="email" id="email" name="email" class="form-control" value="<?php echo htmlspecialchars((string)($user['email'] ?? ''), ENT_QUOTES, 'UTF-8'); ?>" required>
      </div>
      <div class="form-group">
        <label for="company">Company</label>
        <input type="text" id="company" name="company" class="form-control" value="<?php echo htmlspecialchars((string)($user['company'] ?? ''), ENT_QUOTES, 'UTF-8'); ?>" required>
      </div>
      <button type="submit" class="btn btn-primary">Update Profile</button>
    </form>
  </div>
</div>
<?php include_once "footer.php"; ?>
