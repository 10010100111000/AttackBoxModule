<?php
session_start();
if (!isset($_SESSION['user'])) {
    header('Location: login.php');
}
require __DIR__ . '/header.php';
require __DIR__ . '/nav.php';
$db = connectDB();
$message = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST' && isset($_FILES['userData']) && is_uploaded_file($_FILES['userData']['tmp_name'])) {
    $name = basename($_FILES['userData']['name']);
    $size = (int) $_FILES['userData']['size'];
    $data = file_get_contents($_FILES['userData']['tmp_name']);
    $stmt = $db->prepare('INSERT INTO files (name, size, data, user) VALUES (?, ?, ?, ?)');
    $stmt->bind_param('siss', $name, $size, $data, $_SESSION['user']);
    $message = $stmt->execute() ? 'File successfully uploaded!! :)' : 'Error while uploading! :(';
    $stmt->close();
}
if ($_SERVER['REQUEST_METHOD'] === 'POST' && isset($_POST['del'])) {
    $id = (int) $_POST['del'];
    $check = $db->prepare('SELECT protected FROM files WHERE id = ? LIMIT 1');
    $check->bind_param('i', $id);
    $check->execute();
    $row = $check->get_result()->fetch_assoc();
    $check->close();
    if ($row && (int)$row['protected'] === 1) {
        $message = 'This file is protected from deletion!';
    } else {
        $delete = $db->prepare('DELETE FROM files WHERE id = ?');
        $delete->bind_param('i', $id);
        $message = $delete->execute() ? 'Success! File was deleted!' : 'Unable to delete file.';
        $delete->close();
    }
}
$result = $db->query('SELECT id, name, size, user, upload_time FROM files ORDER BY id');
?>
<main class="container">
  <h1>Files</h1>
  <p>Upload files below, uploaded files appear in the table.</p>
  <?php if ($message !== ''): ?><div class="alert"><?php echo htmlspecialchars($message); ?></div><?php endif; ?>
  <form method="post" enctype="multipart/form-data" class="form">
    <label>Select file<input type="file" name="userData" required></label>
    <button type="submit">UPLOAD</button>
  </form>
  <h2>Uploaded Files</h2>
  <table><thead><tr><th>#</th><th>Name</th><th>Size</th><th>User</th><th>Date</th><th>Delete</th></tr></thead><tbody>
  <?php while ($row = $result->fetch_assoc()): ?>
    <tr>
      <td><?php echo (int)$row['id']; ?></td>
      <td><a href="download.php?file=<?php echo (int)$row['id']; ?>"><?php echo htmlspecialchars($row['name']); ?></a></td>
      <td><?php echo (int)$row['size']; ?></td>
      <td><?php echo htmlspecialchars($row['user']); ?></td>
      <td><?php echo htmlspecialchars($row['upload_time']); ?></td>
      <td><form method="post"><button class="danger" type="submit" name="del" value="<?php echo (int)$row['id']; ?>">Delete</button></form></td>
    </tr>
  <?php endwhile; ?>
  </tbody></table>
</main>
<?php $result->free(); $db->close(); require __DIR__ . '/footer.php'; ?>
