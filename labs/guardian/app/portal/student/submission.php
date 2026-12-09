<?php
require_once __DIR__ . '/../includes/auth.php';
require_once __DIR__ . '/../includes/layout.php';
require_once __DIR__ . '/../config/db.php';
$user = requireRole(['student']);
$config = require __DIR__ . '/../config/config.php';
$assignmentId = (int) ($_GET['id'] ?? 0);
$stmt = $pdo->prepare('SELECT a.*,c.course_code,c.course_name FROM assignments a JOIN courses c ON c.course_id=a.course_id JOIN enrollments e ON e.course_id=c.course_id WHERE a.assignment_id=? AND e.user_id=? LIMIT 1');
$stmt->execute([$assignmentId,$user['user_id']]);
$assignment = $stmt->fetch();
if (!$assignment) { http_response_code(404); exit('Assignment not found'); }
if (empty($_SESSION['upload_csrf'])) $_SESSION['upload_csrf'] = bin2hex(random_bytes(24));
$error = '';
$success = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    if (!hash_equals((string) $_SESSION['upload_csrf'], (string) ($_POST['csrf_token'] ?? ''))) {
        $error = 'Your form has expired. Please reload and try again.';
    } elseif (!isset($_FILES['attachment']) || $_FILES['attachment']['error'] !== UPLOAD_ERR_OK) {
        $error = 'Choose a document to upload.';
    } else {
        $original = basename((string) $_FILES['attachment']['name']);
        $extension = strtolower(pathinfo($original, PATHINFO_EXTENSION));
        if (!in_array($extension, ['xlsx','docx'], true)) {
            $error = 'Only XLSX and DOCX documents are accepted.';
        } else {
            $stored = bin2hex(random_bytes(16)) . '.' . $extension;
            $destination = $config['upload_dir'] . '/' . $stored;
            if (move_uploaded_file($_FILES['attachment']['tmp_name'], $destination)) {
                $insert = $pdo->prepare("INSERT INTO submissions (assignment_id,student_id,attachment_name,original_name,status) VALUES (?,?,?,?, 'submitted')");
                $insert->execute([$assignmentId,$user['user_id'],$stored,$original]);
                $success = 'Your document was submitted successfully and is waiting for lecturer review.';
            } else $error = 'The document could not be stored. Please try again.';
        }
    }
}
renderHeader('Assignment Submission');
?>
<div class="page-heading"><p class="eyebrow"><?= e($assignment['course_code']) ?></p><h1><?= e($assignment['title']) ?></h1><p>Due <?= e($assignment['due_date']) ?></p></div>
<section class="panel narrow">
<p><?= e($assignment['description']) ?></p>
<?php if ($error !== ''): ?><?php notice($error,'error'); ?><?php endif; ?>
<?php if ($success !== ''): ?><?php notice($success,'success'); ?><?php endif; ?>
<form method="post" enctype="multipart/form-data">
<input type="hidden" name="csrf_token" value="<?= e($_SESSION['upload_csrf']) ?>">
<label>Assignment document<input type="file" name="attachment" accept=".xlsx,.docx" required></label>
<button type="submit">Submit assignment</button>
</form>
</section>
<?php renderFooter(); ?>
