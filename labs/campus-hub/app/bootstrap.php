<?php
declare(strict_types=1);

const CAMPUS_ROOT = __DIR__ . '/..';
const CAMPUS_DB_PATH = '/var/lib/campus-hub/campus.sqlite';

if (session_status() !== PHP_SESSION_ACTIVE) {
    session_name('CAMPUSHUBSESSID');
    session_set_cookie_params([
        'lifetime' => 0,
        'path' => '/',
        'httponly' => true,
        'secure' => !empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off',
        'samesite' => 'Lax',
    ]);
    session_start();
}

function campus_db(): PDO
{
    static $pdo = null;
    if ($pdo instanceof PDO) {
        return $pdo;
    }

    $directory = dirname(CAMPUS_DB_PATH);
    if (!is_dir($directory)) {
        mkdir($directory, 0770, true);
    }

    $pdo = new PDO('sqlite:' . CAMPUS_DB_PATH, null, null, [
        PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
        PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
        PDO::ATTR_EMULATE_PREPARES => false,
    ]);
    $pdo->exec('PRAGMA foreign_keys = ON');
    $pdo->exec('PRAGMA busy_timeout = 5000');
    return $pdo;
}

function campus_h(mixed $value): string
{
    return htmlspecialchars((string) $value, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
}

function campus_money(int $cents): string
{
    return '¥' . number_format($cents / 100, 2);
}

function campus_role_label(string $role): string
{
    return [
        'student' => '学生',
        'teacher' => '教师',
        'repair_staff' => '后勤维修',
        'admin' => '系统管理员',
        'support_staff' => '信息化服务台',
    ][$role] ?? $role;
}

function campus_course_role_label(string $role): string
{
    return [
        'assistant' => '课程助教',
        'instructor' => '任课教师',
        'staff' => '课程工作人员',
    ][$role] ?? $role;
}

function campus_identity_event_label(string $event): string
{
    return [
        'account_activated' => '统一身份认证完成',
        'email_changed' => '联系邮箱变更',
    ][$event] ?? $event;
}

function campus_order_status_label(string $status): string
{
    return [
        'pending' => '待支付',
        'paid' => '已支付',
    ][$status] ?? $status;
}

function campus_payment_status_label(string $status): string
{
    return [
        'authorized' => '待确认',
        'paid' => '已结算',
    ][$status] ?? $status;
}

function campus_transaction_type_label(string $type): string
{
    return [
        'topup' => '校园卡充值',
        'canteen_payment' => '食堂消费',
    ][$type] ?? $type;
}

function campus_repair_status_label(string $status): string
{
    return [
        'submitted' => '待受理',
        'processing' => '处理中',
        'completed' => '已完成',
    ][$status] ?? $status;
}

function campus_redirect(string $page, array $query = []): never
{
    $query = array_merge(['page' => $page], $query);
    header('Location: /index.php?' . http_build_query($query), true, 303);
    exit;
}

function campus_flash(string $message, string $type = 'success'): void
{
    $_SESSION['campus_flash'] = ['message' => $message, 'type' => $type];
}

function campus_take_flash(): ?array
{
    $flash = $_SESSION['campus_flash'] ?? null;
    unset($_SESSION['campus_flash']);
    return is_array($flash) ? $flash : null;
}

function campus_csrf_token(): string
{
    if (empty($_SESSION['campus_csrf'])) {
        $_SESSION['campus_csrf'] = bin2hex(random_bytes(24));
    }
    return (string) $_SESSION['campus_csrf'];
}

function campus_csrf_field(): string
{
    return '<input type="hidden" name="csrf_token" value="' .
        campus_h(campus_csrf_token()) . '">';
}

function campus_verify_csrf(): void
{
    $submitted = (string) ($_POST['csrf_token'] ?? '');
    $known = (string) ($_SESSION['campus_csrf'] ?? '');
    if ($known === '' || !hash_equals($known, $submitted)) {
        http_response_code(419);
        exit('请求已过期，请刷新页面后重试。');
    }
}

function campus_current_user(): ?array
{
    static $loaded = false;
    static $user = null;
    if ($loaded) {
        return $user;
    }
    $loaded = true;

    $userId = (int) ($_SESSION['campus_user_id'] ?? 0);
    if ($userId < 1) {
        return null;
    }

    $statement = campus_db()->prepare('SELECT * FROM users WHERE id = ?');
    $statement->execute([$userId]);
    $user = $statement->fetch() ?: null;
    if (!$user) {
        unset($_SESSION['campus_user_id']);
    }
    return $user;
}

function campus_require_login(): array
{
    $user = campus_current_user();
    if (!$user) {
        campus_redirect('login');
    }
    return $user;
}

function campus_require_active(): array
{
    $user = campus_require_login();
    if ((int) $user['active'] !== 1) {
        campus_redirect('activate');
    }
    return $user;
}

function campus_require_role(array $roles): array
{
    $user = campus_require_active();
    if (!in_array($user['role'], $roles, true)) {
        http_response_code(403);
        exit('你没有权限访问此页面。');
    }
    return $user;
}

function campus_flag(string $key): string
{
    static $manifest = null;
    if ($manifest === null) {
        $path = CAMPUS_ROOT . '/flags/releases/0.2.0.json';
        $manifest = json_decode((string) file_get_contents($path), true);
    }
    return (string) ($manifest['flags'][$key] ?? '');
}

function campus_form(string $action, string $extra = ''): string
{
    return '<form method="post" action="/index.php" ' . $extra . '>' .
        '<input type="hidden" name="action" value="' . campus_h($action) . '">' .
        campus_csrf_field();
}

function campus_end_form(): string
{
    return '</form>';
}

function campus_json(array $payload, int $status = 200): never
{
    http_response_code($status);
    header('Content-Type: application/json; charset=utf-8');
    header('Cache-Control: no-store');
    echo json_encode($payload, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
    exit;
}

function campus_record_identity_event(int $userId, string $type, string $note): void
{
    $statement = campus_db()->prepare(
        'INSERT INTO identity_events (user_id, event_type, note, created_at) VALUES (?, ?, ?, CURRENT_TIMESTAMP)'
    );
    $statement->execute([$userId, $type, $note]);
}
