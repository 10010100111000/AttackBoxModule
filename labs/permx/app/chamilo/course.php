<?php
require __DIR__ . '/main/inc/portal.lib.php';

$user = permx_current_user();
$courseId = isset($_GET['id']) ? (int) $_GET['id'] : 0;
$pdo = permx_db();

if ($_SERVER['REQUEST_METHOD'] === 'POST' && ($_POST['action'] ?? '') === 'enroll' && $user && $courseId > 0) {
    $exists = $pdo->prepare('SELECT id FROM courses WHERE id = ?');
    $exists->execute([$courseId]);
    if ($exists->fetchColumn() !== false) {
        $statement = $pdo->prepare("INSERT IGNORE INTO enrollments (user_id, course_id, status) VALUES (?, ?, 'active')");
        $statement->execute([(int) $user['id'], $courseId]);
        permx_flash('success', 'You are now enrolled in this course.');
        header('Location: /course.php?id=' . $courseId, true, 303);
        exit;
    }
}

$statement = $pdo->prepare(
    'SELECT c.id, c.code, c.title, c.category, c.description, c.language,
            CONCAT(u.first_name, " ", u.last_name) AS instructor
     FROM courses c JOIN users u ON u.id = c.teacher_id
     WHERE c.id = ? LIMIT 1'
);
$statement->execute([$courseId]);
$course = $statement->fetch();
if (!$course) {
    http_response_code(404);
    portal_header('Course not found', $user);
    ?>
    <section class="page-head"><div class="wrap"><p class="eyebrow">404</p><h1>Course not found</h1><p class="lead-small">The requested course does not exist in this campus catalogue.</p><p><a class="button" href="/courses.php">Back to courses</a></p></div></section>
    <?php
    portal_footer();
    exit;
}

$isEnrolled = false;
if ($user) {
    $enrollment = $pdo->prepare('SELECT status FROM enrollments WHERE user_id = ? AND course_id = ?');
    $enrollment->execute([(int) $user['id'], $courseId]);
    $isEnrolled = $enrollment->fetchColumn() !== false;
}
$announcements = $pdo->prepare('SELECT title, body, published_at FROM announcements WHERE course_id = ? ORDER BY published_at DESC, id DESC');
$announcements->execute([$courseId]);
$announcements = $announcements->fetchAll();
$documents = $pdo->prepare('SELECT title, filename, description, size_bytes FROM documents WHERE course_id = ? ORDER BY id');
$documents->execute([$courseId]);
$documents = $documents->fetchAll();

portal_header($course['title'], $user);
?>
<section class="page-head">
  <div class="wrap">
    <p class="eyebrow"><?= permx_h($course['code']) ?> · <?= permx_h($course['category']) ?></p>
    <h1><?= permx_h($course['title']) ?></h1>
    <p class="lead-small"><?= permx_h($course['description']) ?></p>
    <div class="meta-row">
      <span><strong>Instructor:</strong> <?= permx_h($course['instructor']) ?></span>
      <span><strong>Language:</strong> <?= permx_h(ucfirst($course['language'])) ?></span>
      <span><strong>Status:</strong> <?= $isEnrolled ? 'Enrolled' : 'Open for enrolment' ?></span>
    </div>
    <?php if ($user && !$isEnrolled): ?>
      <form method="post" action="/course.php?id=<?= (int) $course['id'] ?>" class="inline-form">
        <input type="hidden" name="action" value="enroll">
        <button class="button" type="submit">Enrol in this course</button>
      </form>
    <?php elseif (!$user): ?>
      <p><a class="button" href="/index.php#login">Sign in to enrol</a></p>
    <?php endif; ?>
  </div>
</section>

<section class="section">
  <div class="wrap detail-grid">
    <div>
      <h2>Announcements</h2>
      <div class="stack">
        <?php foreach ($announcements as $announcement): ?>
          <article class="panel">
            <h3><?= permx_h($announcement['title']) ?></h3>
            <p class="fine">Published <?= permx_h(date('Y-m-d', strtotime($announcement['published_at']))) ?></p>
            <p><?= permx_h($announcement['body']) ?></p>
          </article>
        <?php endforeach; ?>
      </div>
    </div>
    <aside>
      <h2>Course documents</h2>
      <div class="stack">
        <?php foreach ($documents as $document): ?>
          <article class="panel document">
            <h3><?= permx_h($document['title']) ?></h3>
            <p class="fine"><?= permx_h($document['filename']) ?> · <?= number_format(((int) $document['size_bytes']) / 1024, 0) ?> KB</p>
            <p><?= permx_h($document['description']) ?></p>
          </article>
        <?php endforeach; ?>
      </div>
    </aside>
  </div>
</section>
<?php portal_footer(); ?>
