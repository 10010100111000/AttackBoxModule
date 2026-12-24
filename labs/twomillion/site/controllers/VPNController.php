<?php
require_once __DIR__ . '/BaseController.php';

class VPNController extends BaseController
{
    public function generate_user_vpn($router): string
    {
        return $this->regenerate_user_vpn($router);
    }

    public function regenerate_user_vpn($router, $user = null): string
    {
        if ($user !== null) {
            // Intentionally mirrors the original unquoted argument flow.
            exec("/bin/bash /var/www/html/VPN/gen.sh $user", $output, $returnCode);
            return '';
        }

        if (!isset($_SESSION['loggedin']) || $_SESSION['loggedin'] !== true
            || empty($_SESSION['username'])) {
            http_response_code(401);
            return '';
        }

        $username = $this->remove_special_chars((string)$_SESSION['username']);
        exec("/bin/bash /var/www/html/VPN/gen.sh $username", $output, $returnCode);
        return $this->download_vpn($username . '.ovpn');
    }

    public function download_user_vpn($router): string
    {
        if (!isset($_SESSION['loggedin']) || $_SESSION['loggedin'] !== true
            || empty($_SESSION['username'])) {
            http_response_code(401);
            return '';
        }

        $username = $this->remove_special_chars((string)$_SESSION['username']);
        return $this->download_vpn($username . '.ovpn');
    }

    public function admin_vpn($router): string
    {
        if (!isset($_SESSION['loggedin']) || $_SESSION['loggedin'] !== true) {
            http_response_code(401);
            return '';
        }
        if (!isset($_SESSION['is_admin']) || $_SESSION['is_admin'] !== 1) {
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
        if (!$json || empty($json->username)) {
            return $this->json([
                'status' => 'danger',
                'message' => 'Missing parameter: username'
            ]);
        }

        $username = (string)$json->username;
        $this->regenerate_user_vpn($router, $username);
        $output = shell_exec("/usr/bin/cat /var/www/html/VPN/user/$username.ovpn");
        return is_array($output) ? implode("<br>", $output) : (string)$output;
    }

    private function download_vpn(string $fileName): string
    {
        $path = '/var/www/html/VPN/user/' . basename($fileName);
        if (!is_file($path)) {
            http_response_code(404);
            return '';
        }

        header('Content-Type: application/octet-stream');
        header('Content-Disposition: attachment; filename="' . basename($fileName) . '"');
        header('Content-Length: ' . filesize($path));
        return (string)file_get_contents($path);
    }

    private function remove_special_chars(string $value): string
    {
        return preg_replace('/[^A-Za-z0-9_-]/', '', $value);
    }
}
