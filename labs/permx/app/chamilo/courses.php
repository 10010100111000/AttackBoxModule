<?php
require __DIR__ . '/main/inc/portal.lib.php';

$user = permx_current_user();
$courses = permx_db()->query(
    'SELECT c.id, c.code, c.title, c.category, c.description, c.language,
            CONCAT(u.first_name, " ", u.last_name) AS instructor,
            (SELECT COUNT(*) FROM enrollments e WHERE e.course_id = c.id) AS learners
     FROM courses c JOIN users u ON u.id = c.teacher_id
     ORDER BY c.id'
)->fetchAll();
portal_header('Course catalogue', $user);
?>
<section class="page-head">
  <div class="wrap">
    <p class="eyebrow">Course catalogue</p>
    <h1>Published courses</h1>
    <p class="lead-small">Explore the current PermX Online Campus catalogue. Open a course to review its description, announcements and documents.</p>
  </div>
</section>
<section class="section">
  <div class="wrap">
    <div class="card-grid">
      <?php foreach ($courses as $course): ?>
        <article class="course-card">
          <span class="pill"><?= permx_h($course['category']) ?></span>
          <h3><a href="/course.php?id=<?= (int) $course['id'] ?>"><?= permx_h($course['title']) ?></a></h3>
          <p class="course-code"><?= permx_h($course['code']) ?> · <?= permx_h(ucfirst($course['language'])) ?></p>
          <p><?= permx_h($course['description']) ?></p>
          <dl class="course-meta">
            <div><dt>Instructor</dt><dd><?= permx_h($course['instructor']) ?></dd></div>
            <div><dt>Learners</dt><dd><?= (int) $course['learners'] ?></dd></div>
          </dl>
          <a class="text-link" href="/course.php?id=<?= (int) $course['id'] ?>">View course details →</a>
        </article>
      <?php endforeach; ?>
    </div>
  </div>
</section>
<?php portal_footer(); ?>
