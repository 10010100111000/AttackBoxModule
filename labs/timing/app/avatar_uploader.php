<?php
include_once "admin_auth_check.php";
include_once "header.php";
?>
<div class="container">
  <div class="card">
    <h2>Upload avatar</h2>
    <form action="upload.php" method="post" enctype="multipart/form-data">
      <div class="form-group">
        <label for="fileToUpload">Select image:</label>
        <input type="file" name="fileToUpload" id="fileToUpload" class="form-control" required>
      </div>
      <button type="submit" name="submit" class="btn btn-primary">Upload Image</button>
    </form>
  </div>
</div>
<?php include_once "footer.php"; ?>
