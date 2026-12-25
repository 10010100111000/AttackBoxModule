<?php
require_once __DIR__ . '/BaseController.php';

class HomeController extends BaseController
{
    private function user_view(string $name): string
    {
        $html = $this->view($name);
        $username = htmlspecialchars(
            (string)($_SESSION['username'] ?? ''),
            ENT_QUOTES | ENT_SUBSTITUTE,
            'UTF-8'
        );
        return str_replace(
            ['>member</span>', 'Control Panel: member', 'openvpn member.ovpn'],
            ['>' . $username . '</span>', 'Control Panel: ' . $username, 'openvpn ' . $username . '.ovpn'],
            $html
        );
    }

    public function index($router): string
    {
        return $this->view('index.html');
    }

    public function invite($router): string
    {
        return $this->view('invite.html');
    }

    public function home($router): string
    {
        $this->require_login();
        return $this->user_view('home.html');
    }

    public function access($router): string
    {
        $this->require_login();
        return $this->user_view('access.html');
    }

    public function change_log($router): string
    {
        $this->require_login();
        return $this->view('changelog.html');
    }

    public function rules($router): string
    {
        $this->require_login();
        return $this->view('rules.html');
    }

    public function not_found($router): string
    {
        return $this->view('404.html');
    }
}
