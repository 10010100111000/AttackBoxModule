<?php
declare(strict_types=1);

/**
 * Initialise the local Chamilo training database and apply the idempotent
 * portal schema/seed. Safe to run on every target start.
 */

function permx_fail(string $message): never
{
    fwrite(STDERR, '[permx-init-db] ' . $message . PHP_EOL);
    exit(1);
}

$configFile = '/var/www/chamilo/app/config/configuration.php';
if (!is_file($configFile)) {
    permx_fail('configuration.php is missing');
}
require $configFile;

$config = $_configuration ?? null;
if (!is_array($config)) {
    permx_fail('configuration.php did not define $_configuration');
}

$dbName = (string) ($config['main_database'] ?? 'chamilo');
$dbUser = (string) ($config['db_user'] ?? 'chamilo');
$dbPass = (string) ($config['db_password'] ?? '');
if (!preg_match('/^[A-Za-z0-9_]+$/', $dbName) || !preg_match('/^[A-Za-z0-9_]+$/', $dbUser) || $dbPass === '') {
    permx_fail('database configuration values are invalid');
}

$socket = '/run/mysqld/mysqld.sock';
try {
    $root = new PDO(
        'mysql:unix_socket=' . $socket . ';charset=utf8mb4',
        'root',
        '',
        [
            PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
            PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
        ]
    );
    $root->exec("CREATE DATABASE IF NOT EXISTS `{$dbName}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci");
    $quotedPassword = $root->quote($dbPass);
    foreach (['localhost', '127.0.0.1'] as $host) {
        $root->exec("CREATE USER IF NOT EXISTS '{$dbUser}'@'{$host}' IDENTIFIED BY {$quotedPassword}");
        $root->exec("ALTER USER '{$dbUser}'@'{$host}' IDENTIFIED BY {$quotedPassword}");
        $root->exec("GRANT ALL PRIVILEGES ON `{$dbName}`.* TO '{$dbUser}'@'{$host}'");
    }
    $root->exec('FLUSH PRIVILEGES');
} catch (Throwable $error) {
    permx_fail('root database setup failed: ' . $error->getMessage());
}

try {
    $pdo = new PDO(
        "mysql:host=127.0.0.1;port=3306;dbname={$dbName};charset=utf8mb4",
        $dbUser,
        $dbPass,
        [
            PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
            PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
        ]
    );
    $pdo->exec('SET NAMES utf8mb4');

    $statements = [
        "CREATE TABLE IF NOT EXISTS schema_migrations (
            version VARCHAR(50) NOT NULL PRIMARY KEY,
            applied_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci",
        "CREATE TABLE IF NOT EXISTS users (
            id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(50) NOT NULL UNIQUE,
            password_hash VARCHAR(255) NOT NULL,
            first_name VARCHAR(80) NOT NULL,
            last_name VARCHAR(80) NOT NULL,
            email VARCHAR(150) NOT NULL UNIQUE,
            role VARCHAR(20) NOT NULL DEFAULT 'student',
            status TINYINT NOT NULL DEFAULT 1,
            created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci",
        "CREATE TABLE IF NOT EXISTS courses (
            id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
            code VARCHAR(32) NOT NULL UNIQUE,
            title VARCHAR(180) NOT NULL,
            category VARCHAR(100) NOT NULL,
            description TEXT NOT NULL,
            teacher_id INT NOT NULL,
            language VARCHAR(20) NOT NULL DEFAULT 'english',
            created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci",
        "CREATE TABLE IF NOT EXISTS enrollments (
            user_id INT NOT NULL,
            course_id INT NOT NULL,
            status VARCHAR(20) NOT NULL DEFAULT 'active',
            enrolled_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (user_id, course_id)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci",
        "CREATE TABLE IF NOT EXISTS announcements (
            id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
            course_id INT NOT NULL,
            title VARCHAR(180) NOT NULL,
            body TEXT NOT NULL,
            author_id INT NOT NULL,
            published_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
            UNIQUE KEY uniq_announcement_course_title (course_id, title)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci",
        "CREATE TABLE IF NOT EXISTS documents (
            id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
            course_id INT NOT NULL,
            title VARCHAR(180) NOT NULL,
            filename VARCHAR(180) NOT NULL,
            description VARCHAR(255) NOT NULL,
            size_bytes INT NOT NULL DEFAULT 0,
            uploaded_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
            UNIQUE KEY uniq_document_course_title (course_id, title)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci",
        "CREATE TABLE IF NOT EXISTS settings (
            name VARCHAR(80) NOT NULL PRIMARY KEY,
            value VARCHAR(255) NOT NULL
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci",
    ];
    foreach ($statements as $statement) {
        $pdo->exec($statement);
    }
    $pdo->exec("INSERT IGNORE INTO schema_migrations (version) VALUES ('0.1.0')");

    $defaultSettings = [
        'site_name' => 'PermX Online Campus',
        'platform' => 'Chamilo',
        'platform_version' => '1.11.24',
        'support_name' => 'Davis Miller',
        'support_email' => 'admin@permx.trytopwn.test',
    ];
    $settingStatement = $pdo->prepare(
        'INSERT IGNORE INTO settings (name, value) VALUES (?, ?)'
    );
    foreach ($defaultSettings as $name => $value) {
        $settingStatement->execute([$name, $value]);
    }

    $seedMarker = $pdo->prepare("SELECT value FROM settings WHERE name = 'seed_version'");
    $seedMarker->execute();
    $alreadySeeded = $seedMarker->fetchColumn() === '0.1.0';

    if (!$alreadySeeded) {
        $users = [
            ['admin', 'PermX_Admin_2026!', 'Davis', 'Miller', 'admin@permx.trytopwn.test', 'admin'],
            ['teacher', 'PermX_Teacher_2026!', 'Sarah', 'Chen', 'sarah.chen@permx.trytopwn.test', 'teacher'],
            ['student', 'PermX_Student_2026!', 'Alex', 'Morgan', 'alex.morgan@permx.trytopwn.test', 'student'],
        ];
        $userStatement = $pdo->prepare(
            'INSERT INTO users (username, password_hash, first_name, last_name, email, role, status)
             VALUES (?, ?, ?, ?, ?, ?, 1)
             ON DUPLICATE KEY UPDATE
               first_name = VALUES(first_name),
               last_name = VALUES(last_name),
               email = VALUES(email),
               role = VALUES(role),
               status = 1'
        );
        foreach ($users as [$username, $password, $firstName, $lastName, $email, $role]) {
            $userStatement->execute([
                $username,
                password_hash($password, PASSWORD_BCRYPT),
                $firstName,
                $lastName,
                $email,
                $role,
            ]);
        }

        $userIds = [];
        foreach ($pdo->query('SELECT id, username FROM users') as $row) {
            $userIds[$row['username']] = (int) $row['id'];
        }
        $teacherId = $userIds['teacher'] ?? 0;

        $courses = [
            [
                'NET101',
                'Network Security Fundamentals',
                'Cybersecurity',
                'Build a practical foundation in network protocols, packet analysis, access control and defensive monitoring. The course combines short readings, guided labs and weekly knowledge checks.',
            ],
            [
                'WEB202',
                'Web Application Security',
                'Cybersecurity',
                'Examine how modern web applications handle input, authentication and file processing. Practice reviewing HTTP traffic and documenting findings in a structured assessment.',
            ],
            [
                'EDU110',
                'Digital Learning Design',
                'Education',
                'Plan accessible online lessons, organise course materials and design clear assessment activities for blended learning programmes.',
            ],
        ];
        $courseStatement = $pdo->prepare(
            'INSERT INTO courses (code, title, category, description, teacher_id, language)
             VALUES (?, ?, ?, ?, ?, ?)
             ON DUPLICATE KEY UPDATE
               title = VALUES(title),
               category = VALUES(category),
               description = VALUES(description),
               teacher_id = VALUES(teacher_id),
               language = VALUES(language)'
        );
        foreach ($courses as [$code, $title, $category, $description]) {
            $courseStatement->execute([$code, $title, $category, $description, $teacherId, 'english']);
        }

        $courseIds = [];
        $courseRows = $pdo->query('SELECT id, code FROM courses');
        foreach ($courseRows as $row) {
            $courseIds[$row['code']] = (int) $row['id'];
        }

        $enrollments = [
            ['admin', 'NET101'], ['admin', 'WEB202'], ['admin', 'EDU110'],
            ['teacher', 'NET101'], ['teacher', 'WEB202'], ['teacher', 'EDU110'],
            ['student', 'NET101'], ['student', 'WEB202'],
        ];
        $enrollmentStatement = $pdo->prepare(
            "INSERT IGNORE INTO enrollments (user_id, course_id, status) VALUES (?, ?, 'active')"
        );
        foreach ($enrollments as [$username, $code]) {
            $enrollmentStatement->execute([$userIds[$username], $courseIds[$code]]);
        }

        $announcements = [
            ['NET101', 'Welcome to Network Security Fundamentals', 'Review the course schedule and complete the introductory lab before the first live session.'],
            ['NET101', 'Packet capture workshop', 'This week we will compare normal and unusual traffic patterns using a small training capture.'],
            ['WEB202', 'Welcome to Web Application Security', 'The first module introduces HTTP requests, responses and the assessment checklist used throughout the course.'],
            ['WEB202', 'File processing case study', 'Read the case study on upload workflows before Thursday and note any validation questions you would ask.'],
            ['EDU110', 'Course design templates available', 'The lesson plan and accessibility checklist templates have been added to the course documents.'],
        ];
        $announcementStatement = $pdo->prepare(
            'INSERT IGNORE INTO announcements (course_id, title, body, author_id) VALUES (?, ?, ?, ?)'
        );
        foreach ($announcements as [$code, $title, $body]) {
            $announcementStatement->execute([$courseIds[$code], $title, $body, $teacherId]);
        }

        $documents = [
            ['NET101', 'NET101 Syllabus', 'net101-syllabus.pdf', 'Course outline, weekly topics and assessment weighting.', 184320],
            ['NET101', 'Packet Analysis Worksheet', 'net101-packet-worksheet.pdf', 'Guided worksheet for the packet analysis lab.', 96512],
            ['WEB202', 'WEB202 Syllabus', 'web202-syllabus.pdf', 'Course outline and lab schedule.', 176128],
            ['WEB202', 'HTTP Review Checklist', 'web202-http-checklist.pdf', 'Checklist for reviewing requests, responses and access boundaries.', 87040],
            ['EDU110', 'Accessible Lesson Plan Template', 'edu110-lesson-plan-template.docx', 'Editable lesson plan template with accessibility prompts.', 43008],
        ];
        $documentStatement = $pdo->prepare(
            'INSERT IGNORE INTO documents (course_id, title, filename, description, size_bytes) VALUES (?, ?, ?, ?, ?)'
        );
        foreach ($documents as [$code, $title, $filename, $description, $size]) {
            $documentStatement->execute([$courseIds[$code], $title, $filename, $description, $size]);
        }

        $pdo->exec("INSERT INTO settings (name, value) VALUES ('seed_version', '0.1.0')
                    ON DUPLICATE KEY UPDATE value = VALUES(value)");
    }
} catch (Throwable $error) {
    permx_fail('database migration/seed failed: ' . $error->getMessage());
}

fwrite(STDOUT, "[permx-init-db] schema and seed ready\n");
