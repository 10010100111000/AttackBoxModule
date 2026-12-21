<?php
include_once "header.php";
include_once "admin_auth_check.php";

$uploadMessage = "";
$uploadOk = 1;

if ($_SERVER['REQUEST_METHOD'] === 'POST' && isset($_FILES["fileToUpload"])) {
    $upload_dir = "images/uploads/";
    if (!file_exists($upload_dir)) {
        mkdir($upload_dir, 0777, true);
    }

    $file_hash = uniqid();
    $file_name = md5('$file_hash' . time()) . '_' . basename($_FILES["fileToUpload"]["name"]);
    $target_file = $upload_dir . $file_name;
    $imageFileType = strtolower(pathinfo($target_file, PATHINFO_EXTENSION));

    if ($imageFileType != "jpg") {
        $uploadMessage = "This extension is not allowed.";
        $uploadOk = 0;
    }

    if ($uploadOk === 1) {
        if (move_uploaded_file($_FILES["fileToUpload"]["tmp_name"], $target_file)) {
            $uploadMessage = "The file has been uploaded.";
        } else {
            $uploadMessage = "Sorry, there was an error uploading your file.";
        }
    }
}
?>
<div class="container">
  <div class="card">
    <h2>Admin Panel - Upload Avatar</h2>
    <?php if ($uploadMessage !== ""): ?>
      <div class="alert <?php echo $uploadOk === 1 ? 'alert-success' : 'alert-danger'; ?>">
        <?php echo htmlspecialchars($uploadMessage, ENT_QUOTES, 'UTF-8'); ?>
      </div>
    <?php endif; ?>
    <form action="upload.php" method="post" enctype="multipart/form-data">
      <div class="form-group">
        <label for="fileToUpload">Select JPG image to upload:</label>
        <input type="file" name="fileToUpload" id="fileToUpload" class="form-control" required>
      </div>
      <button type="submit" name="submit" class="btn btn-primary">Upload Image</button>
    </form>
  </div>
</div>
<?php include_once "footer.php"; ?>
