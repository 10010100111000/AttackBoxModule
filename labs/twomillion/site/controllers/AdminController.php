<?php
require_once __DIR__ . '/BaseController.php';

class AdminController extends BaseController
{
    public function is_admin($router): string
    {
        if (!isset($_SESSION['loggedin']) || $_SESSION['loggedin'] !== true
            || !isset($_SESSION['username'])) {
            http_response_code(401);
            return '';
        }

        $user = Database::getDatabase()->query(
            'SELECT is_admin FROM users WHERE username = ? LIMIT 1',
            ['s' => [$_SESSION['username']]]
        );
        $record = $user ? $user->fetch_assoc() : null;

        if ($record && (int)$record['is_admin'] === 1) {
            return $this->json(['message' => true]);
        }
        return $this->json(['message' => false]);
    }

    public function update_settings($router): string
    {
        $is_admin = $this->is_admin($router);
        if (!$is_admin) {
            http_response_code(401);
            return '';
        }

        if (($_SERVER['CONTENT_TYPE'] ?? '') !== 'application/json') {
            return $this->json([
                'status' => 'danger',
                'message' => 'Invalid content type.'
            ]);
        }

        $body = file_get_contents('php://input');
        $json = json_decode($body);
        if (!$json || empty($json->email)) {
            return $this->json([
                'status' => 'danger',
                'message' => 'Missing parameter: email'
            ]);
        }
        if (!isset($json->is_admin) || ($json->is_admin !== 1 && $json->is_admin !== 0)) {
            return $this->json([
                'status' => 'danger',
                'message' => 'Variable is_admin needs to be either 0 or 1.'
            ]);
        }

        Database::getDatabase()->query(
            'UPDATE users SET is_admin = ? WHERE email = ?',
            ['i' => [$json->is_admin], 's' => [$json->email]],
            false
        );

        return $this->json([
            'status' => 'success',
            'message' => 'User settings updated successfully.'
        ]);
    }
}
