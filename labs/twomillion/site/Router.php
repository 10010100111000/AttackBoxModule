<?php

final class Router
{
    private array $routes = [];

    public function new(string $method, string $path, string $controller): void
    {
        $this->routes[] = [
            'method' => strtoupper($method),
            'path' => $path,
            'controller' => $controller
        ];
    }

    public function match(): string
    {
        $method = strtoupper($_SERVER['REQUEST_METHOD'] ?? 'GET');
        $path = parse_url($_SERVER['REQUEST_URI'] ?? '/', PHP_URL_PATH) ?: '/';
        $allowed = [];

        foreach ($this->routes as $route) {
            if ($route['path'] !== $path) {
                continue;
            }
            $allowed[] = $route['method'];
            if ($route['method'] !== $method) {
                continue;
            }

            [$class, $action] = explode('@', $route['controller'], 2);
            $file = __DIR__ . '/controllers/' . $class . '.php';
            if (!is_file($file)) {
                http_response_code(500);
                return 'Controller not found.';
            }

            require_once $file;
            $controller = new $class();
            return (string)$controller->{$action}($this);
        }

        if ($allowed) {
            http_response_code(405);
            header('Allow: ' . implode(', ', array_unique($allowed)));
            return '';
        }

        http_response_code(404);
        require_once __DIR__ . '/controllers/HomeController.php';
        return (string)(new HomeController())->not_found($this);
    }
}
