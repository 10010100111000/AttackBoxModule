<?php
/**
 * Minimal runtime bootstrap for the pinned Chamilo 1.11.24 BigUpload component.
 * It provides the path constants, language strings and session helpers expected
 * by main/inc/lib/javascript/bigupload/inc/bigUpload.php.
 */

if (!defined('PERMX_CHAMILO_BRIDGE')) {
    define('PERMX_CHAMILO_BRIDGE', true);
    define('SYS_PATH', '/var/www/chamilo/');
    define('SYS_CODE_PATH', '/var/www/chamilo/main/');
    define('SYS_LANG_PATH', '/var/www/chamilo/main/inc/lang/');
    define('SYS_ARCHIVE_PATH', '/var/www/chamilo/var/tmp/');
    define('LIBRARY_PATH', '/var/www/chamilo/main/inc/lib/');
    define('WEB_PATH', 'http://lms.permx.trytopwn.test/');
    define('WEB_CODE_PATH', 'http://lms.permx.trytopwn.test/main/');
}

require_once __DIR__ . '/../../app/config/configuration.php';

if (!function_exists('api_get_path')) {
    function api_get_path(string $path): string
    {
        // The pinned BigUpload component passes the already-resolved
        // SYS_CODE_PATH and WEB_CODE_PATH values to this API.
        if (in_array($path, [SYS_PATH, SYS_CODE_PATH, SYS_ARCHIVE_PATH, WEB_PATH, WEB_CODE_PATH], true)) {
            return $path;
        }
        return defined($path) ? (string) constant($path) : '';
    }
}

if (!function_exists('api_replace_dangerous_char')) {
    function api_replace_dangerous_char(string $string): string
    {
        return (string) preg_replace('/[^A-Za-z0-9_.-]/', '_', $string);
    }
}

if (!function_exists('disable_dangerous_file')) {
    function disable_dangerous_file(string $filename): string
    {
        return str_replace(["\0", '/', '\\'], '_', $filename);
    }
}

if (!function_exists('getIniMaxFileSizeInBytes')) {
    function getIniMaxFileSizeInBytes(string $setting = 'upload_max_filesize'): int
    {
        $value = trim((string) ini_get($setting));
        if ($value === '') {
            return 2 * 1024 * 1024;
        }
        $unit = strtolower(substr($value, -1));
        $number = (int) $value;
        switch ($unit) {
            case 'g':
                return $number * 1024 * 1024 * 1024;
            case 'm':
                return $number * 1024 * 1024;
            case 'k':
                return $number * 1024;
            default:
                return $number;
        }
    }
}

if (!function_exists('get_lang')) {
    function get_lang(string $variable): string
    {
        $messages = [
            'FileUploadSucces' => 'File upload successful',
            'UplFileTooBig' => 'The file is too big',
            'UplUnableToSaveFile' => 'Unable to save the uploaded file',
            'UnableToDeleteTempFile' => 'Unable to delete the temporary file',
        ];
        return $messages[$variable] ?? $variable;
    }
}

if (!function_exists('api_get_configuration_value')) {
    function api_get_configuration_value(string $variable): mixed
    {
        global $_configuration;
        try {
            $config = $_configuration ?? [];
            $pdo = new PDO(
                'mysql:host=127.0.0.1;port=3306;dbname=' . ($config['main_database'] ?? 'chamilo') . ';charset=utf8mb4',
                (string) ($config['db_user'] ?? ''),
                (string) ($config['db_password'] ?? ''),
                [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION]
            );
            $statement = $pdo->prepare('SELECT value FROM settings WHERE name = ?');
            $statement->execute([$variable]);
            $value = $statement->fetchColumn();
            return $value === false ? null : $value;
        } catch (Throwable $error) {
            return null;
        }
    }
}

if (!function_exists('api_get_course_info')) {
    function api_get_course_info(): array
    {
        return [];
    }
}

if (!function_exists('api_get_session_id')) {
    function api_get_session_id(): int
    {
        return 0;
    }
}

if (!function_exists('api_get_group_id')) {
    function api_get_group_id(): int
    {
        return 0;
    }
}

if (!function_exists('api_get_user_id')) {
    function api_get_user_id(): int
    {
        return isset($_SESSION['user_id']) ? (int) $_SESSION['user_id'] : 0;
    }
}

if (!function_exists('api_get_cidreq')) {
    function api_get_cidreq(): string
    {
        return '';
    }
}

if (!class_exists('ChamiloSession')) {
    class ChamiloSession
    {
        public static function read(string $key, mixed $default = null): mixed
        {
            return $_SESSION[$key] ?? $default;
        }

        public static function write(string $key, mixed $value): void
        {
            $_SESSION[$key] = $value;
        }
    }
}

if (!class_exists('DocumentManager')) {
    class DocumentManager
    {
        public static function upload_document(mixed ...$arguments): bool
        {
            return true;
        }
    }
}

if (PHP_SAPI !== 'cli' && session_status() !== PHP_SESSION_ACTIVE) {
    session_start();
}
