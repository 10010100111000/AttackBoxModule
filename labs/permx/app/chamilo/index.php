<?php
require __DIR__ . '/main/inc/portal.lib.php';

$user = permx_current_user();
$loginUsername = (string) ($_SESSION['login_username'] ?? '');
unset($_SESSION['login_username']);
$pdo = permx_db();
$courses = $pdo->query('SELECT id, code, title, category, description FROM courses ORDER BY id')->fetchAll();
$enrolled = [];
if ($user) {
    $statement = $pdo->prepare(
        'SELECT c.id, c.code, c.title, c.category, c.description
         FROM courses c JOIN enrollments e ON e.course_id = c.id
         WHERE e.user_id = ? ORDER BY c.id'
    );
    $statement->execute([(int) $user['id']]);
    $enrolled = $statement->fetchAll();
}
portal_header('Campus home', $user);
?>
<section class="hero">
  <div class="wrap hero-grid">
    <div>
      <p class="eyebrow">PermX Online Campus</p>
      <?php if ($user): ?>
        <h1>Welcome back, <?= permx_h($user['first_name']) ?>.</h1>
        <p class="lead">Your campus is ready. Continue with your current courses or browse the catalogue for something new.</p>
        <div class="hero-actions">
          <a class="button" href="/courses.php">Browse all courses</a>
          <a class="button button-ghost" href="/documentation/changelog.html">Platform information</a>
        </div>
      <?php else: ?>
        <h1>Focused learning for modern technology teams.</h1>
        <p class="lead">PermX Online Campus brings course materials, instructor announcements and guided learning activities into one clear workspace.</p>
        <div class="hero-actions">
          <a class="button" href="/courses.php">Explore the catalogue</a>
          <a class="button button-ghost" href="#login">Sign in to your campus</a>
        </div>
      <?php endif; ?>
    </div>
    <div class="hero-card">
      <span class="hero-card-label">Campus snapshot</span>
      <dl class="stats">
        <div><dt><?= count($courses) ?></dt><dd>Published courses</dd></div>
        <div><dt>3</dt><dd>Core instructors and learners</dd></div>
        <div><dt>24/7</dt><dd>Course material access</dd></div>
      </dl>
      <p class="fine">Local training portal · Chamilo 1.11.24</p>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <?php if ($user): ?>
      <div class="section-heading">
        <div>
          <p class="eyebrow">Your learning</p>
          <h2>Enrolled courses</h2>
        </div>
        <a class="text-link" href="/courses.php">View full catalogue</a>
      </div>
      <div class="card-grid">
        <?php foreach ($enrolled as $course): ?>
          <article class="course-card">
            <span class="pill"><?= permx_h($course['category']) ?></span>
            <h3><a href="/course.php?id=<?= (int) $course['id'] ?>"><?= permx_h($course['title']) ?></a></h3>
            <p class="course-code"><?= permx_h($course['code']) ?></p>
            <p><?= permx_h($course['description']) ?></p>
            <a class="text-link" href="/course.php?id=<?= (int) $course['id'] ?>">Open course →</a>
          </article>
        <?php endforeach; ?>
      </div>
    <?php else: ?>
      <div class="login-layout">
        <div>
          <p class="eyebrow">Available this term</p>
          <h2>Build practical skills with structured courses.</h2>
          <p class="lead-small">Each course includes an outline, downloadable reference documents and announcements from the instructor. Sign in to see your enrolled courses.</p>
          <div class="mini-course-list">
            <?php foreach ($courses as $course): ?>
              <a href="/course.php?id=<?= (int) $course['id'] ?>">
                <span class="course-code"><?= permx_h($course['code']) ?></span>
                <strong><?= permx_h($course['title']) ?></strong>
                <small><?= permx_h($course['category']) ?></small>
              </a>
            <?php endforeach; ?>
          </div>
        </div>
        <section class="login-card" id="login" aria-labelledby="login-heading">
          <h2 id="login-heading">Sign in to Chamilo</h2>
          <p>Use the account provided for your PermX Online Campus training workspace.</p>
          <form action="/login.php" method="post" class="form-stack">
            <label for="username">Username</label>
            <input id="username" name="username" type="text" value="<?= permx_h($loginUsername) ?>" autocomplete="username" required>
            <label for="password">Password</label>
            <input id="password" name="password" type="password" autocomplete="current-password" required>
            <button class="button button-full" type="submit">Sign in</button>
          </form>
          <p class="fine">Campus administrator: Davis Miller · admin@permx.trytopwn.test</p>
        </section>
      </div>
    <?php endif; ?>
  </div>
</section>

<section class="section section-alt">
  <div class="wrap">
    <div class="section-heading">
      <div>
        <p class="eyebrow">How the campus works</p>
        <h2>Everything in one learning workspace</h2>
      </div>
    </div>
    <div class="feature-grid">
      <article class="feature"><h3>Course catalogue</h3><p>Browse published courses, categories and instructor details before choosing a learning path.</p></article>
      <article class="feature"><h3>Announcements</h3><p>Read timely updates and preparation notes posted by instructors inside each course.</p></article>
      <article class="feature"><h3>Course documents</h3><p>Find syllabi, worksheets and editable templates together with file descriptions.</p></article>
    </div>
  </div>
</section>
<?php portal_footer(); ?>
