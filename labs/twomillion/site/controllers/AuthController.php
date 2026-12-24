<?php
require_once __DIR__ . '/BaseController.php';

class AuthController extends BaseController
{
    public function get_register($router): string
    {
        return $this->view('register.html');
    }

    public function get_login($router): string
    {
        return $this->view('login.html');
    }

    public function is_authenticated($router): string
    {
        return $this->json([
            'loggedin' => isset($_SESSION['loggedin']) && $_SESSION['loggedin'] === true,
            'username' => $_SESSION['username'] ?? null,
            'is_admin' => (int)($_SESSION['is_admin'] ?? 0)
        ]);
    }

    public function post_register($router): string
    {
        $username = trim((string)($_POST['username'] ?? ''));
        $email = trim((string)($_POST['email'] ?? ''));
        $password = (string)($_POST['password'] ?? '');
        $confirmation = (string)($_POST['password_confirmation'] ?? '');
        $code = trim((string)($_POST['code'] ?? ''));

        if (!preg_match('/^[A-Za-z0-9_.-]{3,32}$/', $username)
            || !filter_var($email, FILTER_VALIDATE_EMAIL)
            || strlen($password) < 8
            || $password !== $confirmation) {
            header('Location: /register?error=Invalid+registration+details', true, 302);
            return '';
        }

        $db = Database::getDatabase();
        $invite = $db->query(
            'SELECT id FROM invite_codes WHERE code = ? AND used = 0 LIMIT 1',
            ['s' => [$code]]
        );
        if (!$invite || $invite->num_rows !== 1) {
            header('Location: /register?error=Code+is+invalid', true, 302);
            return '';
        }

        $hash = password_hash($password, PASSWORD_BCRYPT);
        $inserted = $db->query(
            'INSERT INTO users (username, email, password, is_admin) VALUES (?, ?, ?, 0)',
            ['s' => [$username, $email, $hash]],
            false
        );
        if (!$inserted) {
            header('Location: /register?error=Username+or+email+already+exists', true, 302);
            return '';
        }

        $db->query(
            'UPDATE invite_codes SET used = 1, used_by = ? WHERE code = ?',
            ['s' => [$username, $code]],
            false
        );
        header('Location: /login?registered=1', true, 302);
        return '';
    }

    public function post_login($router): string
    {
        $email = trim((string)($_POST['email'] ?? ''));
        $password = (string)($_POST['password'] ?? '');
        if ($email === '' || $password === '') {
            header('Location: /login?error=Please+enter+an+email', true, 302);
            return '';
        }

        $result = Database::getDatabase()->query(
            'SELECT id, username, email, password, is_admin FROM users WHERE email = ? LIMIT 1',
            ['s' => [$email]]
        );
        $user = $result ? $result->fetch_assoc() : null;
        if (!$user || !password_verify($password, $user['password'])) {
            header('Location: /login?error=User+not+found', true, 302);
            return '';
        }

        session_regenerate_id(true);
        $_SESSION['loggedin'] = true;
        $_SESSION['username'] = $user['username'];
        $_SESSION['email'] = $user['email'];
        $_SESSION['user_id'] = (int)$user['id'];
        $_SESSION['is_admin'] = (int)$user['is_admin'];

        header('Location: /home', true, 302);
        return '';
    }

    public function logout($router): string
    {
        $_SESSION = [];
        if (ini_get('session.use_cookies')) {
            $params = session_get_cookie_params();
            setcookie(session_name(), '', time() - 42000, $params['path'], $params['domain'], $params['secure'], $params['httponly']);
        }
        session_destroy();
        header('Location: /login', true, 302);
        return '';
    }
}
