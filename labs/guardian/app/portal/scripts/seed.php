<?php
declare(strict_types=1);
require __DIR__ . '/../config/db.php';
$config = require __DIR__ . '/../config/config.php';

$adminPassword = getenv('GUARDIAN_ADMIN_PASSWORD');
$lecturerPassword = getenv('GUARDIAN_LECTURER_PASSWORD');
$crinPassword = getenv('GUARDIAN_CRIN_PASSWORD');
$guardianDomain = getenv('GUARDIAN_DOMAIN');
if (!$adminPassword || !$lecturerPassword || !$crinPassword || !$guardianDomain) {
    throw new RuntimeException('Guardian staff account bootstrap settings and GUARDIAN_DOMAIN are required');
}
if (!preg_match('/\\A(?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?\\.)+[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?\\z/', $guardianDomain)) {
    throw new RuntimeException('GUARDIAN_DOMAIN must be a valid DNS domain');
}
$emailDomain = 'guardian.' . strtolower($guardianDomain);

$accounts = [
    [1, 'admin', $adminPassword, 'Guardian Administrator', 'admin@' . $emailDomain, 'admin'],
    [2, 'jamil.enockson', null, 'Jamil Enockson', 'jamil.enockson@' . $emailDomain, 'admin'],
    [8, 'sammy.treat', $lecturerPassword, 'Sammy Treat', 'sammy.treat@' . $emailDomain, 'lecturer'],
    [9, 'crin.hambidge', $crinPassword, 'Crin Hambidge', 'crin.hambidge@' . $emailDomain, 'lecturer'],
    [13, 'GU0142023', 'GU1234', 'Anvith Student', 'gu0142023@' . $emailDomain, 'student'],
    [14, 'GU6262023', 'GU1234', 'Lina Student', 'gu6262023@' . $emailDomain, 'student'],
    [15, 'GU0702025', 'GU1234', 'Cyrus Student', 'gu0702025@' . $emailDomain, 'student']
];
$insert = $pdo->prepare('INSERT IGNORE INTO users (user_id,username,password_hash,full_name,email,user_role,status) VALUES (?,?,?,?,?,?,?)');
foreach ($accounts as $account) {
    [$id,$username,$plain,$fullName,$email,$role] = $account;
    $passwordHash = $username === 'jamil.enockson'
        ? 'c1d8dfaeee103d01a5aec443a98d31294f98c5b4f09a0f02ff4f9a43ee440250'
        : hash('sha256', $plain . $config['salt']);
    $insert->execute([$id,$username,$passwordHash,$fullName,$email,$role,'active']);
}
$pdo->exec("INSERT IGNORE INTO courses (course_id,course_code,course_name,lecturer_id,term) VALUES
(1,'CS101','Introduction to Computing',8,'Fall 2026'),
(2,'CS204','Web Application Engineering',8,'Fall 2026'),
(3,'BA210','Business Data Analysis',9,'Fall 2026')");
$pdo->exec("INSERT IGNORE INTO enrollments (enrollment_id,course_id,user_id) VALUES (1,1,13),(2,2,13),(3,3,13),(4,1,14),(5,2,14),(6,3,15)");
$pdo->exec("INSERT IGNORE INTO assignments (assignment_id,course_id,title,description,due_date,max_points) VALUES
(1,2,'Web Application Security Review','Prepare a short review of common authentication and input validation weaknesses. Upload your report as XLSX or DOCX.','2027-01-18 23:59:00',100),
(2,1,'Programming Fundamentals','Submit a short program design report.','2026-11-18 23:59:00',100)");
$pdo->exec("INSERT IGNORE INTO grades (grade_id,student_id,course_id,assessment,score,max_score) VALUES
(1,13,1,'Midterm examination',84,100),(2,13,2,'Lab exercise 1',91,100)");

$messages = [
    [1,1,2,'Here is your password for Gitea: DHsNnk3V503','2026-11-14 09:10:00'],
    [2,2,1,'Thanks, I can access the project repository now.','2026-11-14 09:12:00'],
    [3,13,8,'Could you clarify the requirements for the security review?','2026-11-18 13:20:00'],
    [4,8,13,'Please include the authentication and file upload sections.','2026-11-18 13:35:00'],
    [5,1,2,'The private migration note for the legacy student portal is recorded here: TTP{guardian_chat_6f2a9c4e1b8d3075}','2026-11-19 09:05:00']
];
$stmt = $pdo->prepare('INSERT IGNORE INTO messages (message_id,sender_id,receiver_id,message,created_at) VALUES (?,?,?,?,?)');
foreach ($messages as $message) $stmt->execute($message);
echo "Guardian seed complete\n";
