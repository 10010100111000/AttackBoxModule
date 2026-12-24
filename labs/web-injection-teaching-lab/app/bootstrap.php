<?php
declare(strict_types=1);

define('APP_ROOT', __DIR__);
define('PUBLIC_ROOT', dirname(__DIR__) . '/public');
define('LAB_DATA_DIR', getenv('LAB_DATA_DIR') ?: '/var/lib/web-injection-lab');
define('LAB_UPLOAD_DIR', getenv('LAB_UPLOAD_DIR') ?: LAB_DATA_DIR . '/uploads');

if (session_status() !== PHP_SESSION_ACTIVE) {
    session_start();
}

function lab_read_json(string $name): array
{
    $path = LAB_DATA_DIR . '/' . $name;
    if (!is_file($path)) {
        return [];
    }

    $decoded = json_decode((string) file_get_contents($path), true);
    return is_array($decoded) ? $decoded : [];
}

function lab_write_json(string $name, array $data): bool
{
    $path = LAB_DATA_DIR . '/' . $name;
    $temporary = $path . '.' . getmypid() . '.tmp';
    $json = json_encode($data, JSON_PRETTY_PRINT | JSON_UNESCAPED_SLASHES);

    if ($json === false || file_put_contents($temporary, $json . PHP_EOL, LOCK_EX) === false) {
        return false;
    }

    return rename($temporary, $path);
}

function lab_products(): array
{
    return lab_read_json('products.json');
}

function lab_save_products(array $products): bool
{
    return lab_write_json('products.json', array_values($products));
}

function lab_product_by_id(int $id): ?array
{
    foreach (lab_products() as $product) {
        if ((int) ($product['id'] ?? 0) === $id) {
            return $product;
        }
    }

    return null;
}

function lab_e($value): string
{
    return htmlspecialchars((string) $value, ENT_QUOTES, 'UTF-8');
}

function lab_money($value): string
{
    return '$' . number_format((float) $value, 2);
}

function lab_require_admin(): void
{
    if (empty($_SESSION['admin_user'])) {
        header('Location: /admin/login.php');
        exit;
    }
}

function lab_twig(): \Twig\Environment
{
    require_once dirname(APP_ROOT) . '/vendor/autoload.php';

    static $environment = null;
    if ($environment instanceof \Twig\Environment) {
        return $environment;
    }

    $loader = new \Twig\Loader\FilesystemLoader(APP_ROOT . '/views/email');
    $environment = new \Twig\Environment($loader, [
        'autoescape' => 'html',
        'cache' => false,
        'strict_variables' => true,
    ]);

    return $environment;
}

function lab_render_header(string $title): void
{
    $pageTitle = $title;
    require APP_ROOT . '/views/header.php';
}

function lab_render_footer(): void
{
    require APP_ROOT . '/views/footer.php';
}
