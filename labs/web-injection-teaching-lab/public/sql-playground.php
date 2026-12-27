<?php
require __DIR__ . '/../app/bootstrap.php';

if (empty($_SESSION['sql_lesson_intro_seen'])) {
    header('Location: /', true, 302);
    exit;
}

$username = isset($_POST['username']) && is_string($_POST['username']) ? trim($_POST['username']) : '';
$password = isset($_POST['password']) && is_string($_POST['password']) ? $_POST['password'] : '';
$answer = isset($_POST['answer']) && is_string($_POST['answer']) ? trim($_POST['answer']) : '';
$isLoginAttempt = $_SERVER['REQUEST_METHOD'] === 'POST' && isset($_POST['login_submit']);
$isAnswerAttempt = $_SERVER['REQUEST_METHOD'] === 'POST' && isset($_POST['check_answer']);
$answerPassed = false;
$answerMessage = '';

$query = "SELECT id, username, display_name, access_role, access_note FROM sql_lesson_accounts WHERE username = '"
    . $username . "' AND password_hash = SHA2('" . $password . "', 256) LIMIT 1";
$displayQuery = str_replace(
    "SHA2('" . $password . "', 256)",
    "SHA2('[submitted password masked]', 256)",
    $query
);
$trace = [
    'sql' => $displayQuery,
    'rows' => [],
    'error' => '',
    'attempted' => false,
    'username' => '',
    'request' => 'GET /sql-playground.php',
];

if ($isLoginAttempt) {
    try {
        $rows = lab_db('sql_lesson')->query($query)->fetchAll();
        $trace = [
            'sql' => $displayQuery,
            'rows' => $rows,
            'error' => '',
            'attempted' => true,
            'username' => $username,
            'request' => 'POST /sql-playground.php',
        ];
    } catch (PDOException $error) {
        $trace = [
            'sql' => $displayQuery,
            'rows' => [],
            'error' => $error->getMessage(),
            'attempted' => true,
            'username' => $username,
            'request' => 'POST /sql-playground.php',
        ];
    }
    $_SESSION['sql_lesson_last_trace'] = $trace;
} elseif (isset($_SESSION['sql_lesson_last_trace']) && is_array($_SESSION['sql_lesson_last_trace'])) {
    $trace = $_SESSION['sql_lesson_last_trace'];
}

if ($isAnswerAttempt) {
    try {
        $expectedAnswer = lab_db('sql_lesson')->query(
            'SELECT access_note FROM sql_lesson_accounts WHERE id = 1 LIMIT 1'
        )->fetchColumn();
        $answerPassed = !empty($trace['rows'])
            && is_string($expectedAnswer)
            && $expectedAnswer !== ''
            && hash_equals($expectedAnswer, $answer);
    } catch (PDOException $error) {
        error_log('SQL injection lesson answer check failed: ' . $error->getMessage());
    }
    $answerMessage = $answerPassed
        ? 'Correct. The partner login returned a staff record without validating the password.'
        : 'That note does not match the staff record returned by your login request.';
}

$account = isset($trace['rows'][0]) && is_array($trace['rows'][0]) ? $trace['rows'][0] : null;

lab_render_header('SQL Injection · Level 01');
?>
<main class="container-xl sql-lab">
    <header class="sql-lab-heading">
        <div class="sql-lab-heading-meta">
            <span>SQL INJECTION</span>
            <span>LEVEL 01</span>
            <span class="sql-lab-difficulty">BEGINNER</span>
        </div>
        <h1>When a login query trusts its input</h1>
        <p>Northstar’s partner console uses a small legacy sign-in endpoint. Follow the submitted credentials through the backend and see which account the query returns.</p>
    </header>

    <section class="sql-lab-browser" aria-label="Northstar Partner Console">
        <div class="sql-lab-browser-bar">
            <div class="sql-lab-browser-dots" aria-hidden="true"><i></i><i></i><i></i></div>
            <div class="sql-lab-static-address"><span class="sql-lab-lock" aria-hidden="true">●</span> northstar.test/partner/sign-in</div>
        </div>
        <div class="sql-lab-storefront">
            <div class="sql-lab-storefront-brand">
                <a href="/" aria-label="Northstar Supply home"><span class="brand-mark">N</span> NORTHSTAR SUPPLY</a>
                <span>Partner services</span>
            </div>
            <div class="sql-login-layout">
                <div class="sql-login-story">
                    <div class="sql-login-kicker">PARTNER WORKSPACE</div>
                    <h2>Sign in to manage shared catalog updates.</h2>
                    <p>Suppliers use this console to review product changes and release notes. Sign-in is handled by the legacy account lookup below.</p>
                    <?php if ($account !== null): ?>
                        <div class="sql-login-welcome">
                            <div class="sql-login-success-label">SIGNED IN · <?= lab_e($account['access_role']) ?></div>
                            <h3>Welcome, <?= lab_e($account['display_name']) ?>.</h3>
                            <p class="sql-login-note-label">Staff onboarding note</p>
                            <p class="sql-login-note"><?= lab_e($account['access_note']) ?></p>
                        </div>
                    <?php elseif (!empty($trace['attempted'])): ?>
                        <div class="sql-login-denied" role="status">
                            <?= $trace['error'] !== '' ? 'The sign-in request failed. See the database response below.' : 'We could not sign you in with those details.' ?>
                        </div>
                    <?php endif; ?>
                </div>
                <div class="sql-login-card">
                    <div class="sql-login-card-heading">
                        <h3>Partner sign in</h3>
                        <p>Use your Northstar partner account.</p>
                    </div>
                    <form method="post" action="/sql-playground.php" class="sql-login-form">
                        <label for="lesson-username">Username</label>
                        <input class="form-control" id="lesson-username" name="username" value="<?= lab_e((string) ($trace['username'] ?? '')) ?>" placeholder="Your username" autocomplete="username">
                        <label for="lesson-password">Password</label>
                        <input class="form-control" id="lesson-password" name="password" type="password" placeholder="Your password" autocomplete="current-password">
                        <button class="btn btn-primary" type="submit" name="login_submit" value="1">Sign in</button>
                    </form>
                    <div class="sql-login-smallprint">This training login uses a synthetic account dataset.</div>
                </div>
            </div>
        </div>
    </section>

    <div class="sql-lab-workbench">
        <section class="sql-lab-trace" aria-labelledby="sql-lab-trace-title">
            <div class="sql-lab-section-topline">
                <div>
                    <div class="sql-lab-eyebrow">LIVE BACKEND TRACE</div>
                    <h2 id="sql-lab-trace-title">What the server sent to MySQL</h2>
                </div>
                <span class="sql-lab-runtime">PHP · MariaDB</span>
            </div>
            <div class="sql-lab-code-label">Executed query · password text is masked</div>
            <pre class="sql-lab-query"><code><?= lab_e((string) ($trace['sql'] ?? $displayQuery)) ?></code></pre>
            <div class="sql-lab-result-heading">
                <span>Database response</span>
                <?php if (!empty($trace['error'])): ?>
                    <span class="sql-lab-error-label">SQL error returned</span>
                <?php elseif (!empty($trace['attempted'])): ?>
                    <span><?= count($trace['rows'] ?? []) ?> <?= count($trace['rows'] ?? []) === 1 ? 'row' : 'rows' ?></span>
                <?php else: ?>
                    <span>Waiting for sign in</span>
                <?php endif; ?>
            </div>
            <?php if (!empty($trace['error'])): ?>
                <div class="sql-lab-db-error"><code><?= lab_e((string) $trace['error']) ?></code></div>
            <?php elseif (!empty($trace['rows'])): ?>
                <div class="table-responsive sql-lab-table-wrap">
                    <table class="table table-sm table-vcenter sql-lab-table">
                        <thead><tr><th>id</th><th>username</th><th>display_name</th><th>access_role</th><th>access_note</th></tr></thead>
                        <tbody>
                        <?php foreach ($trace['rows'] as $row): ?>
                            <tr>
                                <td><?= lab_e($row['id']) ?></td>
                                <td><?= lab_e($row['username']) ?></td>
                                <td><?= lab_e($row['display_name']) ?></td>
                                <td><?= lab_e($row['access_role']) ?></td>
                                <td><?= lab_e($row['access_note']) ?></td>
                            </tr>
                        <?php endforeach; ?>
                        </tbody>
                    </table>
                </div>
            <?php else: ?>
                <div class="sql-lab-no-rows">No account row was returned for this request.</div>
            <?php endif; ?>
            <div class="sql-lab-request"><?= lab_e((string) ($trace['request'] ?? 'GET /sql-playground.php')) ?></div>
        </section>

        <aside class="sql-lab-mission" aria-labelledby="sql-lab-mission-title">
            <div class="sql-lab-mission-label"><span>MISSION</span><span>01</span></div>
            <h2 id="sql-lab-mission-title">Reach the staff workspace</h2>
            <p>A supplier support ticket mentions that the old partner portal sometimes accepts incomplete sign-in details. Verify what account information the backend returns when the login query is manipulated.</p>
            <p class="sql-lab-task">Sign in without the demo password, then submit the staff onboarding note shown in the returned record.</p>
            <form method="post" action="/sql-playground.php" class="sql-lab-answer-form">
                <label for="lesson-answer">Staff onboarding note</label>
                <input class="form-control" type="text" id="lesson-answer" name="answer" value="<?= lab_e($answer) ?>" placeholder="Enter the returned note" autocomplete="off" spellcheck="false">
                <button class="btn btn-primary" type="submit" name="check_answer" value="1">Check answer</button>
            </form>
            <?php if ($answerMessage !== ''): ?>
                <div class="sql-lab-answer-feedback <?= $answerPassed ? 'is-correct' : 'is-incorrect' ?>" role="status"><?= lab_e($answerMessage) ?></div>
            <?php endif; ?>
            <details class="sql-lab-hint">
                <summary>Need a hint?</summary>
                <p>Compare the username field with the SQL statement. Notice whether the server treats it as a value or part of the query.</p>
            </details>
        </aside>
    </div>
</main>
<?php lab_render_footer(); ?>
