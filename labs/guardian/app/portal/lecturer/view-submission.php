<?php
require_once __DIR__ . '/../includes/auth.php';
require_once __DIR__ . '/../includes/layout.php';
require_once __DIR__ . '/../config/db.php';
require_once __DIR__ . '/../vendor/autoload.php';
$user = requireRole(['lecturer','admin']);
$config = require __DIR__ . '/../config/config.php';
$id = (int) ($_GET['id'] ?? 0);
$sql = 'SELECT s.*,u.full_name,u.username,a.title FROM submissions s JOIN users u ON u.user_id=s.student_id JOIN assignments a ON a.assignment_id=s.assignment_id JOIN courses c ON c.course_id=a.course_id WHERE s.submission_id=?';
$params = [$id];
if ($user['user_role'] === 'lecturer') {
    $sql .= ' AND c.lecturer_id=?';
    $params[] = $user['user_id'];
}
$sql .= ' LIMIT 1';
$stmt = $pdo->prepare($sql);
$stmt->execute($params);
$submission = $stmt->fetch();
if (!$submission) { http_response_code(404); exit('Submission not found'); }
$file = $config['upload_dir'] . '/' . $submission['attachment_name'];
if (!is_file($file)) { http_response_code(404); exit('Submission file not found'); }
if ($submission['status'] === 'submitted') {
    $review = $pdo->prepare("UPDATE submissions SET status='reviewed' WHERE submission_id=? AND status='submitted'");
    $review->execute([$id]);
}
$extension = strtolower(pathinfo($submission['attachment_name'], PATHINFO_EXTENSION));
renderHeader('Document Preview');
?>
<div class="page-heading"><p class="eyebrow">LECTURER REVIEW</p><h1><?= e($submission['title']) ?></h1><p>Submitted by <?= e($submission['full_name']) ?> · <?= e($submission['created_at']) ?></p></div>
<section class="panel"><h2><?= e($submission['original_name']) ?></h2>
<?php if ($extension === 'xlsx'): ?>
<div class="spreadsheet-preview">
<?php
$spreadsheet = \PhpOffice\PhpSpreadsheet\IOFactory::load($file);
$writer = new \PhpOffice\PhpSpreadsheet\Writer\Html($spreadsheet);
$writer->writeAllSheets();
// Intentionally retain vulnerable PhpSpreadsheet 3.7.0 HTML writer output.
echo $writer->generateHTMLAll();
?>
</div>
<?php elseif ($extension === 'docx'): ?>
<?php
$document = \PhpOffice\PhpWord\IOFactory::load($file);
$writer = \PhpOffice\PhpWord\IOFactory::createWriter($document, 'HTML');
ob_start(); $writer->save('php://output'); $docxHtml = (string) ob_get_clean();
echo $docxHtml;
?>
<?php else: ?><?php notice('This document type cannot be previewed.','warning'); ?><?php endif; ?>
</section>
<?php renderFooter(); ?>
