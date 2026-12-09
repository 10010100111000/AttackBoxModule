<?php
require_once __DIR__ . '/../includes/auth.php';
require_once __DIR__ . '/../includes/layout.php';
require_once __DIR__ . '/../config/db.php';
$user = requireRole(['student']);
$stmt = $pdo->prepare('SELECT a.assignment_id,a.title,a.description,a.due_date,c.course_code,c.course_name FROM assignments a JOIN courses c ON c.course_id=a.course_id JOIN enrollments e ON e.course_id=c.course_id WHERE e.user_id=? ORDER BY a.due_date DESC');
$stmt->execute([$user['user_id']]);
$rows = $stmt->fetchAll();
renderHeader('Assignments');
?>
<div class="page-heading"><p class="eyebrow">COURSEWORK</p><h1>Assignments</h1><p>Review upcoming work and submit your documents.</p></div>
<section class="panel table-wrap"><table><thead><tr><th>Course</th><th>Assignment</th><th>Due date</th><th>Action</th></tr></thead><tbody>
<?php foreach ($rows as $row): ?><tr><td><?= e($row['course_code']) ?></td><td><strong><?= e($row['title']) ?></strong><br><small><?= e($row['description']) ?></small></td><td><?= e($row['due_date']) ?></td><td><a href="/student/submission.php?id=<?= e($row['assignment_id']) ?>">View details</a></td></tr><?php endforeach; ?>
</tbody></table></section>
<?php renderFooter(); ?>
