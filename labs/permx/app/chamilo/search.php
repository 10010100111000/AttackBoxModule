<?php
require __DIR__ . '/main/inc/portal.lib.php';

$user = permx_current_user();
$query = trim((string) ($_GET['q'] ?? ''));
$courses = [];
$announcements = [];
$documents = [];

if ($query !== '') {
    $like = '%' . $query . '%';
    $courseStatement = permx_db()->prepare(
        'SELECT id, code, title, category, description
         FROM courses
         WHERE code LIKE ? OR title LIKE ? OR category LIKE ? OR description LIKE ?
         ORDER BY id'
    );
    $courseStatement->execute([$like, $like, $like, $like]);
    $courses = $courseStatement->fetchAll();

    $announcementStatement = permx_db()->prepare(
        'SELECT a.title, a.body, a.published_at, c.code, c.title AS course_title, c.id AS course_id
         FROM announcements a JOIN courses c ON c.id = a.course_id
         WHERE a.title LIKE ? OR a.body LIKE ? OR c.title LIKE ? OR c.code LIKE ?
         ORDER BY a.id'
    );
    $announcementStatement->execute([$like, $like, $like, $like]);
    $announcements = $announcementStatement->fetchAll();

    $documentStatement = permx_db()->prepare(
        'SELECT d.title, d.filename, d.description, c.code, c.id AS course_id
         FROM documents d JOIN courses c ON c.id = d.course_id
         WHERE d.title LIKE ? OR d.description LIKE ? OR d.filename LIKE ? OR c.code LIKE ?
         ORDER BY d.id'
    );
    $documentStatement->execute([$like, $like, $like, $like]);
    $documents = $documentStatement->fetchAll();
}

portal_header('Search', $user);
?>
<section class="page-head">
  <div class="wrap">
    <p class="eyebrow">Campus search</p>
    <h1>Search courses, announcements and documents</h1>
    <form action="/search.php" method="get" class="search-row">
      <label class="sr-only" for="q">Search term</label>
      <input id="q" name="q" type="search" value="<?= permx_h($query) ?>" placeholder="Try a course code, topic or document title" required>
      <button class="button" type="submit">Search</button>
    </form>
  </div>
</section>
<section class="section">
  <div class="wrap">
    <?php if ($query === ''): ?>
      <p class="lead-small">Enter a keyword to look through the published course catalogue, instructor announcements and course documents.</p>
    <?php elseif (!$courses && !$announcements && !$documents): ?>
      <p class="lead-small">No results were found for <strong><?= permx_h($query) ?></strong>. Try a broader term such as “security”, “design” or a course code.</p>
    <?php else: ?>
      <p class="lead-small">Showing results for <strong><?= permx_h($query) ?></strong>.</p>
      <?php if ($courses): ?>
        <h2>Courses</h2>
        <div class="card-grid">
          <?php foreach ($courses as $course): ?>
            <article class="course-card">
              <span class="pill"><?= permx_h($course['category']) ?></span>
              <h3><a href="/course.php?id=<?= (int) $course['id'] ?>"><?= permx_h($course['title']) ?></a></h3>
              <p class="course-code"><?= permx_h($course['code']) ?></p>
              <p><?= permx_h($course['description']) ?></p>
            </article>
          <?php endforeach; ?>
        </div>
      <?php endif; ?>
      <?php if ($announcements): ?>
        <h2 style="margin-top:2rem">Announcements</h2>
        <div class="stack">
          <?php foreach ($announcements as $announcement): ?>
            <article class="panel">
              <h3><?= permx_h($announcement['title']) ?></h3>
              <p class="fine"><?= permx_h($announcement['code']) ?> · <a href="/course.php?id=<?= (int) $announcement['course_id'] ?>"><?= permx_h($announcement['course_title']) ?></a></p>
              <p><?= permx_h($announcement['body']) ?></p>
            </article>
          <?php endforeach; ?>
        </div>
      <?php endif; ?>
      <?php if ($documents): ?>
        <h2 style="margin-top:2rem">Documents</h2>
        <div class="stack">
          <?php foreach ($documents as $document): ?>
            <article class="panel document">
              <h3><?= permx_h($document['title']) ?></h3>
              <p class="fine"><?= permx_h($document['code']) ?> · <?= permx_h($document['filename']) ?> · <a href="/course.php?id=<?= (int) $document['course_id'] ?>">View course</a></p>
              <p><?= permx_h($document['description']) ?></p>
            </article>
          <?php endforeach; ?>
        </div>
      <?php endif; ?>
    <?php endif; ?>
  </div>
</section>
<?php portal_footer(); ?>
