<?php
require_once __DIR__ . '/../includes/auth.php';
require_once __DIR__ . '/../includes/layout.php';
require_once __DIR__ . '/../config/db.php';
$user = requireRole(['lecturer']);
$stmt = $pdo->prepare("SELECT COUNT(*) FROM submissions s JOIN assignments a ON a.assignment_id=s.assignment_id JOIN courses c ON c.course_id=a.course_id WHERE s.status='submitted' AND c.lecturer_id=?");
$stmt->execute([$user['user_id']]);
$count = (int) $stmt->fetchColumn();
$lecturerFlag = trim((string) file_get_contents('/var/lib/guardian/flags/lecturer.txt'));
renderHeader('Lecturer Dashboard');
?>
<div class="page-heading"><p class="eyebrow">TEACHING SERVICES</p><h1>Lecturer Workspace</h1><p>Manage course work, review student submissions and publish notices.</p></div>
<div class="cards">
<section class="panel"><h2>Pending submissions</h2><p class="metric"><?= e($count) ?></p><a href="/lecturer/submissions.php">Review assignments</a></section>
<section class="panel"><h2>Notices</h2><p>Create an announcement for the university notice board.</p><a href="/lecturer/notices/create.php">Create notice</a></section>
<section class="panel"><h2>Profile</h2><p>View your teaching account details.</p><a href="/student/profile.php">Open profile</a></section>
</div>
<section class="panel"><h2>Lecturer workspace reference</h2><p><?= e($lecturerFlag) ?></p></section>
<?php renderFooter(); ?>
