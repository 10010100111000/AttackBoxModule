<?php

class BaseController
{
    protected function view(string $name): string
    {
        $path = __DIR__ . '/../views/' . $name;
        if (!is_file($path)) {
            http_response_code(500);
            return 'View not found.';
        }
        return (string)file_get_contents($path);
    }

    protected function require_login(): void
    {
        if (!isset($_SESSION['loggedin']) || $_SESSION['loggedin'] !== true) {
            header('Location: /login', true, 302);
            exit;
        }
    }

    protected function json($payload): string
    {
        header('Content-Type: application/json; charset=utf-8');
        return (string)json_encode($payload, JSON_UNESCAPED_SLASHES);
    }
}
