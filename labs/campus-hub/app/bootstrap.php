<?php
declare(strict_types=1);

const CAMPUS_ROOT = __DIR__ . '/..';
const CAMPUS_DB_PATH = '/var/lib/campus-hub/campus.sqlite';

function campus_app_for_page(string $page): string
{
    return match ($page) {
        'courses', 'course', 'exams', 'grades', 'teacher' => 'academic',
        'card' => 'finance',
        'repairs', 'repair_detail' => 'housing',
        'support_lookup' => 'support',
        'admin' => 'admin',
        'login', 'register', 'activate', 'account' => 'idp',
        default => 'idp',
    };
}

function campus_resolve_app_id(): string
{
    if (($_GET['sso_context'] ?? $_POST['sso_context'] ?? '') === 'idp') {
        return 'idp';
    }
    if (($_GET['sso'] ?? '') === 'authorize') {
        return 'idp';
    }

    $requested = (string) ($_GET['app'] ?? $_POST['app'] ?? '');
    $allowed = ['academic', 'finance', 'housing', 'support', 'admin'];
    if ($requested !== '') {
        return in_array($requested, $allowed, true) ? $requested : 'idp';
    }

    return campus_app_for_page((string) ($_GET['page'] ?? 'home'));
}

if (session_status() !== PHP_SESSION_ACTIVE) {
    define('CAMPUS_APP_ID', campus_resolve_app_id());
    $sessionName = CAMPUS_APP_ID === 'idp'
        ? 'CAMPUSIDPSESSID'
        : 'CAMPUSSP_' . strtoupper(CAMPUS_APP_ID);
    ini_set('session.use_strict_mode', '1');
    ini_set('session.use_only_cookies', '1');
    ini_set('session.use_trans_sid', '0');
    session_name($sessionName);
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

function campus_scope_links(string $html): string
{
    return (string) preg_replace_callback(
        '/\\b(href|action)="(\\/index\\.php(?:\\?[^"#]*)?)"/',
        static function (array $match): string {
            $attribute = $match[1];
            $url = $match[2];
            $parts = parse_url($url);
            $query = [];
            parse_str((string) ($parts['query'] ?? ''), $query);
            if (isset($query['app']) || isset($query['sso_context'])) {
                return $match[0];
            }

            if ($attribute === 'action') {
                $targetApp = CAMPUS_APP_ID;
            } elseif (($query['sso'] ?? '') === 'authorize') {
                $targetApp = 'idp';
            } else {
                $page = (string) ($query['page'] ?? 'home');
                $targetApp = $page === 'home' ? CAMPUS_APP_ID : campus_app_for_page($page);
            }

            $query[$targetApp === 'idp' ? 'sso_context' : 'app'] = $targetApp === 'idp' ? 'idp' : $targetApp;
            $separator = str_contains($url, '?') ? '&' : '?';
            return $match[1] . '="' . $url . $separator . http_build_query([
                $targetApp === 'idp' ? 'sso_context' : 'app' => $targetApp
            ]) . '"';
        },
        $html
    );
}

function campus_redirect(string $page, array $query = []): never
{
    $query = array_merge(['page' => $page], $query);
    $targetApp = $page === 'home' ? CAMPUS_APP_ID : campus_app_for_page($page);
    if ($targetApp === 'idp') {
        $query['sso_context'] = 'idp';
    } else {
        $query['app'] = $targetApp;
    }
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

    $pdo = campus_db();
    if (CAMPUS_APP_ID === 'idp') {
        $sessionHash = (string) ($_SESSION['campus_idp_session_hash'] ?? '');
        if ($sessionHash === '') {
            return null;
        }
        $statement = $pdo->prepare(
            'SELECT u.* FROM users u
             JOIN sso_idp_sessions s ON s.user_id = u.id
             WHERE s.session_hash = ? AND s.revoked_at IS NULL
               AND s.expires_at > CURRENT_TIMESTAMP'
        );
        $statement->execute([$sessionHash]);
    } else {
        $sessionHash = (string) ($_SESSION['campus_sp_session_hash'] ?? '');
        if ($sessionHash === '') {
            return null;
        }
        $statement = $pdo->prepare(
            'SELECT u.* FROM users u
             JOIN sso_service_sessions s ON s.user_id = u.id
             JOIN sso_idp_sessions i ON i.session_hash = s.idp_session_hash
             WHERE s.session_hash = ? AND s.client_id = ?
               AND s.revoked_at IS NULL AND s.expires_at > CURRENT_TIMESTAMP
               AND i.revoked_at IS NULL AND i.expires_at > CURRENT_TIMESTAMP
               AND u.active = 1'
        );
        $statement->execute([$sessionHash, CAMPUS_APP_ID]);
    }

    $user = $statement->fetch() ?: null;
    if (!$user) {
        unset($_SESSION['campus_user_id']);
        if (CAMPUS_APP_ID === 'idp') {
            unset($_SESSION['campus_idp_session_hash']);
        } else {
            unset($_SESSION['campus_sp_session_hash']);
        }
    }
    return $user;
}

function campus_require_login(): array
{
    $user = campus_current_user();
    if (!$user) {
        if (CAMPUS_APP_ID !== 'idp') {
            campus_sso_start();
        }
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
    $formTarget = CAMPUS_APP_ID === 'idp'
        ? '/index.php?sso_context=idp'
        : '/index.php?app=' . campus_h(CAMPUS_APP_ID);
    return '<form method="post" action="' . $formTarget . '" ' . $extra . '>' .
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
