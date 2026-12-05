<?php
declare(strict_types=1);

function campus_sso_b64url(string $value): string
{
    return rtrim(strtr(base64_encode($value), '+/', '-_'), '=');
}

function campus_sso_client(string $clientId): ?array
{
    $statement = campus_db()->prepare(
        'SELECT * FROM sso_clients WHERE client_id = ? AND active = 1'
    );
    $statement->execute([$clientId]);
    return $statement->fetch() ?: null;
}

function campus_sso_audit(string $clientId, ?int $userId, string $event, string $reference = '', string $details = ''): void
{
    campus_db()->prepare(
        'INSERT INTO sso_audit_events (client_id, user_id, event_type, reference, details)
         VALUES (?, ?, ?, ?, ?)'
    )->execute([$clientId, $userId, $event, $reference, $details]);
}

function campus_sso_register_idp_session(int $userId): string
{
    $previousHash = (string) ($_SESSION['campus_idp_session_hash'] ?? '');
    if ($previousHash !== '') {
        campus_db()->prepare(
            'UPDATE sso_idp_sessions SET revoked_at = CURRENT_TIMESTAMP
             WHERE session_hash = ? AND revoked_at IS NULL'
        )->execute([$previousHash]);
        campus_db()->prepare(
            'UPDATE sso_service_sessions SET revoked_at = CURRENT_TIMESTAMP
             WHERE idp_session_hash = ? AND revoked_at IS NULL'
        )->execute([$previousHash]);
    }
    $sessionHash = hash('sha256', session_id());
    campus_db()->prepare(
        'INSERT INTO sso_idp_sessions (session_hash, user_id, expires_at)
         VALUES (?, ?, datetime(CURRENT_TIMESTAMP, "+8 hours"))'
    )->execute([$sessionHash, $userId]);
    $_SESSION['campus_idp_session_hash'] = $sessionHash;
    return $sessionHash;
}

function campus_sso_start(): never
{
    $clientId = CAMPUS_APP_ID;
    $client = campus_sso_client($clientId);
    if (!$client) {
        http_response_code(404);
        exit('SSO client is not registered.');
    }

    $state = campus_sso_b64url(random_bytes(32));
    $nonce = campus_sso_b64url(random_bytes(32));
    $verifier = campus_sso_b64url(random_bytes(32));
    $challenge = campus_sso_b64url(hash('sha256', $verifier, true));
    $returnPage = (string) ($_GET['page'] ?? 'home');
    $returnParams = $_GET;
    unset($returnParams['app'], $returnParams['page'], $returnParams['sso'], $returnParams['sso_context']);
    $_SESSION['campus_sso_pending'] = [
        'client_id' => $clientId,
        'state' => $state,
        'nonce' => $nonce,
        'code_verifier' => $verifier,
        'return_page' => $returnPage,
        'return_params' => $returnParams,
        'created_at' => time(),
    ];

    $query = http_build_query([
        'sso' => 'authorize',
        'sso_context' => 'idp',
        'client_id' => $clientId,
        'redirect_uri' => $client['redirect_uri'],
        'state' => $state,
        'nonce' => $nonce,
        'code_challenge' => $challenge,
        'code_challenge_method' => 'S256',
    ]);
    header('Location: /index.php?' . $query, true, 302);
    exit;
}

function campus_sso_issue_code(array $request, int $userId): never
{
    $clientId = (string) $request['client_id'];
    $idpSessionHash = (string) ($_SESSION['campus_idp_session_hash'] ?? '');
    if ($idpSessionHash === '') {
        campus_sso_fail(401, '中心身份会话无效，请重新登录。');
    }

    $code = campus_sso_b64url(random_bytes(32));
    $codeHash = hash('sha256', $code);
    campus_db()->prepare(
        'INSERT INTO sso_authorization_codes
         (code_hash, client_id, user_id, redirect_uri, nonce_hash, code_challenge,
          idp_session_hash, expires_at)
         VALUES (?, ?, ?, ?, ?, ?, ?, datetime(CURRENT_TIMESTAMP, "+60 seconds"))'
    )->execute([
        $codeHash,
        $clientId,
        $userId,
        (string) $request['redirect_uri'],
        hash('sha256', (string) $request['nonce']),
        (string) $request['code_challenge'],
        $idpSessionHash,
    ]);
    campus_sso_audit($clientId, $userId, 'authorization_code_issued', $codeHash);

    $separator = str_contains((string) $request['redirect_uri'], '?') ? '&' : '?';
    $target = (string) $request['redirect_uri'] . $separator . http_build_query([
        'code' => $code,
        'state' => (string) $request['state'],
    ]);
    header('Cache-Control: no-store');
    header('Referrer-Policy: no-referrer');
    header('Location: ' . $target, true, 302);
    exit;
}

function campus_sso_validate_authorize_request(): array
{
    $clientId = (string) ($_GET['client_id'] ?? '');
    $redirectUri = (string) ($_GET['redirect_uri'] ?? '');
    $state = (string) ($_GET['state'] ?? '');
    $nonce = (string) ($_GET['nonce'] ?? '');
    $challenge = (string) ($_GET['code_challenge'] ?? '');
    $method = (string) ($_GET['code_challenge_method'] ?? '');

    $client = campus_sso_client($clientId);
    if (!$client || !hash_equals((string) $client['redirect_uri'], $redirectUri)) {
        campus_sso_fail(400, '未知应用或回调地址不匹配。');
    }
    if (
        strlen($state) < 32 || strlen($state) > 128 ||
        strlen($nonce) < 32 || strlen($nonce) > 128 ||
        !preg_match('/^[A-Za-z0-9_-]{43}$/', $challenge) ||
        $method !== 'S256'
    ) {
        campus_sso_fail(400, '登录请求参数无效。');
    }

    return [
        'client_id' => $clientId,
        'redirect_uri' => $redirectUri,
        'state' => $state,
        'nonce' => $nonce,
        'code_challenge' => $challenge,
    ];
}

function campus_sso_authorize(): never
{
    $request = campus_sso_validate_authorize_request();
    $user = campus_current_user();
    if (!$user) {
        $_SESSION['campus_pending_authorize'] = $request;
        campus_redirect('login');
    }
    if ((int) $user['active'] !== 1) {
        $_SESSION['campus_pending_authorize'] = $request;
        campus_redirect('activate');
    }
    campus_sso_issue_code($request, (int) $user['id']);
}

function campus_sso_resume_pending(): void
{
    $request = $_SESSION['campus_pending_authorize'] ?? null;
    if (!is_array($request)) {
        return;
    }
    $userId = (int) ($_SESSION['campus_user_id'] ?? 0);
    if ($userId < 1) {
        return;
    }
    $user = campus_db()->prepare('SELECT active FROM users WHERE id = ?');
    $user->execute([$userId]);
    if ((int) $user->fetchColumn() !== 1) {
        return;
    }
    unset($_SESSION['campus_pending_authorize']);
    campus_sso_issue_code($request, $userId);
}

function campus_sso_callback(): never
{
    if (CAMPUS_APP_ID === 'idp') {
        campus_sso_fail(400, '回调必须由已注册的业务应用处理。');
    }
    $pending = $_SESSION['campus_sso_pending'] ?? null;
    $code = (string) ($_GET['code'] ?? '');
    $state = (string) ($_GET['state'] ?? '');
    if (
        !is_array($pending) ||
        (int) ($pending['created_at'] ?? 0) < time() - 300 ||
        !hash_equals((string) ($pending['state'] ?? ''), $state) ||
        $code === '' ||
        (string) ($pending['client_id'] ?? '') !== CAMPUS_APP_ID
    ) {
        campus_sso_fail(400, '登录响应无效或已过期，请重新发起登录。');
    }

    $client = campus_sso_client(CAMPUS_APP_ID);
    if (!$client) {
        campus_sso_fail(400, '业务应用未注册。');
    }
    $verifier = (string) $pending['code_verifier'];
    $challenge = campus_sso_b64url(hash('sha256', $verifier, true));
    $pdo = campus_db();

    try {
        $pdo->beginTransaction();
        $consume = $pdo->prepare(
            'UPDATE sso_authorization_codes SET consumed_at = CURRENT_TIMESTAMP
             WHERE code_hash = ? AND client_id = ? AND redirect_uri = ?
               AND code_challenge = ? AND consumed_at IS NULL
               AND expires_at > CURRENT_TIMESTAMP'
        );
        $consume->execute([
            hash('sha256', $code),
            CAMPUS_APP_ID,
            (string) $client['redirect_uri'],
            $challenge,
        ]);
        if ($consume->rowCount() !== 1) {
            $pdo->rollBack();
            campus_sso_fail(400, '授权码无效、已使用或不属于当前应用。');
        }

        $lookup = $pdo->prepare(
            'SELECT c.*, u.active, u.role FROM sso_authorization_codes c
             JOIN users u ON u.id = c.user_id
             JOIN sso_idp_sessions i ON i.session_hash = c.idp_session_hash
             WHERE c.code_hash = ? AND i.revoked_at IS NULL
               AND i.expires_at > CURRENT_TIMESTAMP AND u.active = 1'
        );
        $lookup->execute([hash('sha256', $code)]);
        $ticket = $lookup->fetch();
        if (
            !$ticket ||
            !hash_equals((string) $ticket['nonce_hash'], hash('sha256', (string) $pending['nonce']))
        ) {
            $pdo->rollBack();
            campus_sso_fail(400, '身份票据验证失败。');
        }

        session_regenerate_id(true);
        $serviceSessionHash = hash('sha256', session_id());
        $pdo->prepare(
            'INSERT INTO sso_service_sessions
             (session_hash, client_id, user_id, idp_session_hash, role_snapshot, expires_at)
             VALUES (?, ?, ?, ?, ?, datetime(CURRENT_TIMESTAMP, "+8 hours"))'
        )->execute([
            $serviceSessionHash,
            CAMPUS_APP_ID,
            (int) $ticket['user_id'],
            (string) $ticket['idp_session_hash'],
            (string) $ticket['role'],
        ]);

        $_SESSION['campus_user_id'] = (int) $ticket['user_id'];
        $_SESSION['campus_sp_session_hash'] = $serviceSessionHash;
        $_SESSION['campus_sso_client_id'] = CAMPUS_APP_ID;
        unset($_SESSION['campus_sso_pending']);

        campus_sso_audit(CAMPUS_APP_ID, (int) $ticket['user_id'], 'service_session_created', $serviceSessionHash);
        $pdo->commit();
    } catch (Throwable $error) {
        if ($pdo->inTransaction()) {
            $pdo->rollBack();
        }
        throw $error;
    }

    $returnPage = (string) ($pending['return_page'] ?? 'home');
    $returnParams = is_array($pending['return_params'] ?? null)
        ? $pending['return_params']
        : [];
    campus_redirect($returnPage, $returnParams);
}

function campus_sso_logout_current(): never
{
    $pdo = campus_db();
    if (CAMPUS_APP_ID === 'idp') {
        $idpHash = (string) ($_SESSION['campus_idp_session_hash'] ?? '');
        if ($idpHash !== '') {
            $pdo->prepare(
                'UPDATE sso_idp_sessions SET revoked_at = CURRENT_TIMESTAMP
                 WHERE session_hash = ? AND revoked_at IS NULL'
            )->execute([$idpHash]);
            $pdo->prepare(
                'UPDATE sso_service_sessions SET revoked_at = CURRENT_TIMESTAMP
                 WHERE idp_session_hash = ? AND revoked_at IS NULL'
            )->execute([$idpHash]);
            campus_sso_audit(
                'idp',
                isset($_SESSION['campus_user_id']) ? (int) $_SESSION['campus_user_id'] : null,
                'global_logout',
                $idpHash
            );
        }
        $target = '/index.php?page=login&sso_context=idp';
    } else {
        $serviceHash = (string) ($_SESSION['campus_sp_session_hash'] ?? '');
        if ($serviceHash !== '') {
            $pdo->prepare(
                'UPDATE sso_service_sessions SET revoked_at = CURRENT_TIMESTAMP
                 WHERE session_hash = ? AND revoked_at IS NULL'
            )->execute([$serviceHash]);
            campus_sso_audit(
                CAMPUS_APP_ID,
                isset($_SESSION['campus_user_id']) ? (int) $_SESSION['campus_user_id'] : null,
                'service_logout',
                $serviceHash
            );
        }
        $target = '/index.php?page=home&sso_context=idp';
    }

    $_SESSION = [];
    if (ini_get('session.use_cookies')) {
        setcookie(session_name(), '', [
            'expires' => time() - 42000,
            'path' => '/',
            'secure' => !empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off',
            'httponly' => true,
            'samesite' => 'Lax',
        ]);
    }
    session_destroy();
    header('Location: ' . $target, true, 303);
    exit;
}

function campus_sso_fail(int $status, string $message): never
{
    http_response_code($status);
    header('Cache-Control: no-store');
    header('Content-Type: text/html; charset=utf-8');
    echo '<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>统一身份认证</title>';
    echo '<main><h1>登录未完成</h1><p>' . campus_h($message) . '</p>';
    echo '<a href="/index.php?page=login&sso_context=idp">返回统一身份认证</a></main></html>';
    exit;
}
