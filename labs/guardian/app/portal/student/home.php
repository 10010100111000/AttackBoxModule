<?php
require_once __DIR__ . '/../includes/auth.php';
require_once __DIR__ . '/../includes/layout.php';
require_once __DIR__ . '/../config/db.php';
$user = requireRole(['student']);
$stmt = $pdo->prepare('SELECT c.course_code,c.course_name,u.full_name AS lecturer FROM enrollments e JOIN courses c ON c.course_id=e.course_id JOIN users u ON u.user_id=c.lecturer_id WHERE e.user_id=? ORDER BY c.course_code');
$stmt->execute([$user['user_id']]);
$courses = $stmt->fetchAll();
$gradeStmt = $pdo->prepare('SELECT assessment,score,max_score FROM grades WHERE student_id=? ORDER BY graded_at DESC LIMIT 5');
$gradeStmt->execute([$user['user_id']]);
$grades = $gradeStmt->fetchAll();
renderHeader('Student Dashboard');
?>
<div class="page-heading"><p class="eyebrow">STUDENT SERVICES</p><h1>Welcome, <?= e($user['full_name']) ?></h1><p>Your academic overview for the current term.</p></div>
<div class="cards">
<section class="panel"><h2>My Courses</h2><?php foreach ($courses as $course): ?><div class="list-row"><strong><?= e($course['course_code']) ?></strong><span><?= e($course['course_name']) ?></span><small><?= e($course['lecturer']) ?></small></div><?php endforeach; ?></section>
<section class="panel"><h2>Recent Grades</h2><?php foreach ($grades as $grade): ?><div class="list-row"><strong><?= e($grade['assessment']) ?></strong><span><?= e($grade['score']) ?> / <?= e($grade['max_score']) ?></span></div><?php endforeach; ?></section>
<section class="panel"><h2>Quick Links</h2><p><a href="/student/assignments.php">Open assignments</a></p><p><a href="/student/chat.php">Messages and lecturer support</a></p><p><a href="/student/profile.php">My profile</a></p></section>
</div>
<?php renderFooter(); ?>
