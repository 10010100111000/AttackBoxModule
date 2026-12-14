<?php
declare(strict_types=1);

$path = parse_url($_SERVER['REQUEST_URI'] ?? '/', PHP_URL_PATH) ?: '/';

if ($path === '/health') {
    header('Content-Type: application/json; charset=utf-8');
    echo json_encode(['status' => 'ok', 'service' => 'campushub-php-rp'], JSON_THROW_ON_ERROR);
    exit;
}

require dirname(__DIR__) . '/src/bootstrap.php';
require dirname(__DIR__) . '/src/oidc.php';

function h(?string $value): string
{
    return htmlspecialchars($value ?? '', ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
}

function render_page(string $title, string $content): never
{
    header('Content-Type: text/html; charset=utf-8');
    echo '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">';
    echo '<meta name="viewport" content="width=device-width,initial-scale=1">';
    echo '<title>' . h($title) . ' - TTP大学</title><link rel="stylesheet" href="/campus-hub.css">';
    echo '</head><body><header><div class="brand"><span class="seal">T</span><span><strong>TTP大学</strong><small>统一信息门户</small></span></div>';
    echo '<a href="/">学校门户</a></header><main>' . $content . '</main>';
    echo '<footer>版权所有 © 2026 TTP大学　信息化建设与管理中心</footer></body></html>';
    exit;
}

function clear_oidc_transaction(): void
{
    unset($_SESSION['oidc_state'], $_SESSION['oidc_nonce'], $_SESSION['oidc_pkce']);
}

function clear_local_session(): void
{
    $_SESSION = [];
    if (ini_get('session.use_cookies')) {
        $params = session_get_cookie_params();
        setcookie(session_name(), '', [
            'expires' => time() - 42000,
            'path' => $params['path'] ?: '/',
            'secure' => (bool) $params['secure'],
            'httponly' => true,
            'samesite' => 'Lax',
        ]);
    }
    session_destroy();
}

try {
    if ($path === '/login') {
        $provider = campus_oidc_provider();
        $authorizationUrl = $provider->getAuthorizationUrl([
            'scope' => ['openid', 'profile', 'email'],
        ]);

        $_SESSION['oidc_state'] = $provider->getState();
        $_SESSION['oidc_nonce'] = $provider->getNonce();
        $_SESSION['oidc_pkce'] = $provider->getPkceCode();

        header('Location: ' . $authorizationUrl, true, 302);
        exit;
    }

    if ($path === '/oidc/callback') {
        if (isset($_GET['error'])) {
            clear_oidc_transaction();
            render_page('登录未完成', '<section class="panel"><h1>登录未完成</h1><p>统一身份认证未能完成本次登录，请返回后重试。</p><a href="/">返回门户</a></section>');
        }

        $receivedState = is_string($_GET['state'] ?? null) ? $_GET['state'] : '';
        $expectedState = is_string($_SESSION['oidc_state'] ?? null) ? $_SESSION['oidc_state'] : '';
        $code = is_string($_GET['code'] ?? null) ? $_GET['code'] : '';
        $nonce = is_string($_SESSION['oidc_nonce'] ?? null) ? $_SESSION['oidc_nonce'] : '';
        $verifier = is_string($_SESSION['oidc_pkce'] ?? null) ? $_SESSION['oidc_pkce'] : '';

        if ($expectedState === '' || !hash_equals($expectedState, $receivedState)
            || $code === '' || $nonce === '' || $verifier === '') {
            clear_oidc_transaction();
            http_response_code(400);
            render_page('登录请求无效', '<section class="panel"><h1>登录请求无效</h1><p>登录状态校验失败，请重新从学校门户发起登录。</p><a href="/">返回门户</a></section>');
        }

        $provider = campus_oidc_provider();
        $provider->setNonce($nonce);
        $token = $provider->getAccessToken('authorization_code', [
            'code' => $code,
            'code_verifier' => $verifier,
            'iss' => is_string($_GET['iss'] ?? null) ? $_GET['iss'] : null,
        ]);

        $resourceOwner = $provider->getResourceOwner($token);
        $claims = $resourceOwner->toArray();
        $tokenValues = $token->getValues();

        session_regenerate_id(true);
        $_SESSION['campus_user'] = [
            'sub' => $resourceOwner->getId(),
            'name' => $resourceOwner->getName(),
            'email' => $resourceOwner->getEmail(),
            'preferred_username' => $claims['preferred_username'] ?? null,
            'email_verified' => (bool) ($claims['email_verified'] ?? false),
        ];
        $_SESSION['oidc_id_token'] = $tokenValues['id_token'] ?? null;
        $_SESSION['csrf_token'] = bin2hex(random_bytes(32));
        clear_oidc_transaction();

        header('Location: /', true, 303);
        exit;
    }

    if ($path === '/logout') {
        if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
            http_response_code(405);
            header('Allow: POST');
            render_page('请求方法不允许', '<section class="panel"><h1>请求方法不允许</h1></section>');
        }

        $csrf = is_string($_POST['_csrf'] ?? null) ? $_POST['_csrf'] : '';
        $expected = is_string($_SESSION['csrf_token'] ?? null) ? $_SESSION['csrf_token'] : '';
        if ($expected === '' || !hash_equals($expected, $csrf)) {
            http_response_code(403);
            render_page('请求校验失败', '<section class="panel"><h1>请求校验失败</h1><p>请返回门户后重试。</p></section>');
        }

        $idToken = is_string($_SESSION['oidc_id_token'] ?? null) ? $_SESSION['oidc_id_token'] : '';
        $postLogoutUri = env_value('OIDC_POST_LOGOUT_URI', env_value('APP_BASE_URL', 'http://hub.campus.test:8080') . '/');
        $logoutEndpoint = campus_oidc_provider()->getEndSessionEndpoint();
        clear_local_session();

        if ($logoutEndpoint && $idToken !== '') {
            $query = http_build_query([
                'id_token_hint' => $idToken,
                'post_logout_redirect_uri' => $postLogoutUri,
            ]);
            header('Location: ' . $logoutEndpoint . '?' . $query, true, 302);
            exit;
        }

        header('Location: /', true, 303);
        exit;
    }

    if ($path !== '/') {
        http_response_code(404);
        render_page('页面不存在', '<section class="panel"><h1>页面不存在</h1><a href="/">返回门户</a></section>');
    }

    $user = $_SESSION['campus_user'] ?? null;
    if (!is_array($user)) {
        render_page('校园信息门户', '<section class="panel"><div class="eyebrow">TTP大学 · 校园信息门户</div><h1>欢迎访问校园信息门户</h1><p>请使用学校统一身份账号登录，访问已授权的校园服务。</p><a class="primary" href="/login">统一身份认证登录</a></section>');
    }

    $csrf = is_string($_SESSION['csrf_token'] ?? null) ? $_SESSION['csrf_token'] : '';
    render_page('个人门户', '<section class="panel"><div class="eyebrow">个人信息门户</div><h1>欢迎回来，' . h($user['name'] ?? '同学') . '</h1>'
        . '<dl><dt>校园账号</dt><dd>' . h($user['preferred_username'] ?? '') . '</dd>'
        . '<dt>身份标识</dt><dd>' . h($user['sub'] ?? '') . '</dd>'
        . '<dt>电子邮箱</dt><dd>' . h($user['email'] ?? '') . '</dd></dl>'
        . '<p class="muted">当前页面只展示认证身份。课程、成绩、财务和其他业务权限仍由各业务系统独立检查。</p>'
        . '<form method="post" action="/logout"><input type="hidden" name="_csrf" value="' . h($csrf) . '"><button type="submit">退出校园账号</button></form></section>');
} catch (Throwable $error) {
    error_log('[campushub-php-rp] ' . $error::class . ': ' . $error->getMessage());
    http_response_code(500);
    render_page('服务暂时不可用', '<section class="panel"><h1>服务暂时不可用</h1><p>本次请求未能完成，请稍后重试或联系信息化服务中心。</p><a href="/">返回门户</a></section>');
}
