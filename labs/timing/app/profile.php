<?php
include_once "header.php";
include_once "db_conn.php";

$id = $_SESSION['userid'];
$statement = $pdo->prepare("SELECT * FROM users WHERE id = :id");
$statement->execute(array('id' => $id));
$user = $statement->fetch(PDO::FETCH_ASSOC);
?>
<script src="js/profile.js"></script>
<div class="container">
  <div class="alert alert-success" id="alert-profile-update" style="display:none">
    <strong>Success!</strong> Profile was updated.
  </div>
  <div class="card">
    <h1>Edit Profile</h1>
    <hr>
    <h3>Personal info</h3>
    <form class="form-horizontal" role="form" id="editForm" action="#" method="POST">
      <div class="form-group">
        <label for="firstName">First name:</label>
        <input class="form-control" type="text" name="firstName" id="firstName"
          value="<?php if (!empty($user['firstName'])) echo htmlspecialchars($user['firstName'], ENT_QUOTES, 'UTF-8'); ?>">
      </div>
      <div class="form-group">
        <label for="lastName">Last name:</label>
        <input class="form-control" type="text" name="lastName" id="lastName"
          value="<?php if (!empty($user['lastName'])) echo htmlspecialchars($user['lastName'], ENT_QUOTES, 'UTF-8'); ?>">
      </div>
      <div class="form-group">
        <label for="company">Company:</label>
        <input class="form-control" type="text" name="company" id="company"
          value="<?php if (!empty($user['company'])) echo htmlspecialchars($user['company'], ENT_QUOTES, 'UTF-8'); ?>">
      </div>
      <div class="form-group">
        <label for="email">Email:</label>
        <input class="form-control" type="text" name="email" id="email"
          value="<?php if (!empty($user['email'])) echo htmlspecialchars($user['email'], ENT_QUOTES, 'UTF-8'); ?>">
      </div>
      <button type="button" onclick="updateProfile()" class="btn btn-primary">Update</button>
    </form>
  </div>
</div>
<?php include_once "footer.php"; ?>
