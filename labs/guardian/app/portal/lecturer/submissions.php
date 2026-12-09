<?php
require_once __DIR__ . '/../includes/auth.php';
require_once __DIR__ . '/../includes/layout.php';
require_once __DIR__ . '/../config/db.php';
$user = requireRole(['lecturer','admin']);
$sql = "SELECT s.submission_id,s.original_name,s.created_at,s.status,u.full_name,u.username,a.title,c.course_code FROM submissions s JOIN users u ON u.user_id=s.student_id JOIN assignments a ON a.assignment_id=s.assignment_id JOIN courses c ON c.course_id=a.course_id";
$params = [];
if ($user['user_role'] === 'lecturer') {
    $sql .= ' WHERE c.lecturer_id = ?';
    $params[] = $user['user_id'];
}
$sql .= ' ORDER BY s.created_at DESC';
$stmt = $pdo->prepare($sql);
$stmt->execute($params);
$rows = $stmt->fetchAll();
renderHeader('Assignment Review');
?>
<div class="page-heading"><p class="eyebrow">LECTURER WORKSPACE</p><h1>Assignment Submissions</h1><p>Review uploaded student documents and provide feedback.</p></div>
<section class="panel table-wrap"><table><thead><tr><th>Student</th><th>Course</th><th>Assignment</th><th>File</th><th>Submitted</th><th>Status</th><th>Review</th></tr></thead><tbody>
<?php foreach ($rows as $row): ?><tr><td><?= e($row['full_name']) ?><br><small><?= e($row['username']) ?></small></td><td><?= e($row['course_code']) ?></td><td><?= e($row['title']) ?></td><td><?= e($row['original_name']) ?></td><td><?= e($row['created_at']) ?></td><td><?= e($row['status']) ?></td><td><a data-submission-id="<?= e($row['submission_id']) ?>" data-review-status="<?= e($row['status']) ?>" href="/lecturer/view-submission.php?id=<?= e($row['submission_id']) ?>">View document</a></td></tr><?php endforeach; ?>
</tbody></table></section>
<?php renderFooter(); ?>
