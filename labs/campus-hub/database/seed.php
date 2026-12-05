<?php
declare(strict_types=1);

require_once __DIR__ . '/../app/bootstrap.php';

$pdo = campus_db();
$pdo->exec((string) file_get_contents(__DIR__ . '/schema.sql'));

$publicOrigin = rtrim(
    (string) (getenv('CAMPUS_SSO_PUBLIC_ORIGIN') ?: 'http://campus-hub.ttp.test:8000'),
    '/'
);
$clients = [
    ['academic', '教务系统'],
    ['finance', '财务与校园生活'],
    ['housing', '宿舍与后勤'],
    ['support', '信息化服务台'],
    ['admin', '系统管理中心'],
];
$upsertClient = $pdo->prepare(
    'INSERT INTO sso_clients (client_id, display_name, redirect_uri, active)
     VALUES (?, ?, ?, 1)
     ON CONFLICT(client_id) DO UPDATE SET
       display_name = excluded.display_name,
       redirect_uri = excluded.redirect_uri,
       active = 1'
);
foreach ($clients as [$clientId, $displayName]) {
    $redirectUri = $publicOrigin . '/index.php?app=' . rawurlencode($clientId) . '&sso=callback';
    $upsertClient->execute([$clientId, $displayName, $redirectUri]);
}

$manifest = json_decode(
    (string) file_get_contents(CAMPUS_ROOT . '/flags/releases/0.2.0.json'),
    true
);
$flags = $manifest['flags'] ?? [];

$users = [
    [1001, '20230001', 'zhangwei', '张伟', 'zhangwei@stu.campus.test', 'student', '信息工程学院', 'student2026'],
    [1002, '20230002', 'lisi', '李思', 'lisi@stu.campus.test', 'student', '计算机学院', 'student2026'],
    [2001, '20200011', 'teacher_wang', '王老师', 'wang@campus.test', 'teacher', '信息工程学院', 'teacher2026'],
    [2002, '20200012', 'teacher_chen', '陈老师', 'chen@campus.test', 'teacher', '计算机学院', 'teacher2026'],
    [3001, '90001001', 'repair_liu', '刘师傅', 'liu@campus.test', 'repair_staff', '后勤保障处', 'repair2026'],
    [4001, '90002001', 'support_zhou', '周老师', 'support@campus.test', 'support_staff', '信息化服务台', 'support2026'],
    [9001, '90000001', 'campus_admin', '系统管理员', 'admin@campus.test', 'admin', '信息化办公室', 'admin2026'],
];

$insertUser = $pdo->prepare(
    'INSERT OR IGNORE INTO users
     (id, student_no, username, password_hash, display_name, email, email_verified, active, role, department)
     VALUES (?, ?, ?, ?, ?, ?, 1, 1, ?, ?)'
);
foreach ($users as [$id, $studentNo, $username, $name, $email, $role, $department, $password]) {
    $insertUser->execute([
        $id, $studentNo, $username, password_hash($password, PASSWORD_DEFAULT),
        $name, $email, $role, $department,
    ]);
}

$courses = [
    [101, 'WEB-2101', 'Web 安全基础', 2001, '信息工程学院', 36, 3, '2026-2027 秋季', 'Web 应用、身份认证与安全开发基础课程。'],
    [102, 'CS-2203', '数据结构与算法', 2002, '计算机学院', 48, 4, '2026-2027 秋季', '数据结构、算法分析与课程实验。'],
    [103, 'DB-2302', '数据库系统原理', 2002, '计算机学院', 42, 3, '2026-2027 秋季', '关系模型、SQL、事务与数据库设计。'],
];
$insertCourse = $pdo->prepare(
    'INSERT OR IGNORE INTO courses
     (id, course_code, title, teacher_id, department, capacity, credits, semester, description)
     VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)'
);
foreach ($courses as $course) {
    $insertCourse->execute($course);
}

$groups = [
    [1001, 101, 'Web 安全实验一组', '实验安排：每周三下午，信息楼 A204。'],
    [1002, 102, '数据结构跨院系实验组', (string) ($flags['course_group'] ?? '')],
    [1003, 103, '数据库课程项目组', '项目选题请在第六周前提交。'],
];
$insertGroup = $pdo->prepare(
    'INSERT OR IGNORE INTO course_groups (id, course_id, group_name, student_note) VALUES (?, ?, ?, ?)'
);
foreach ($groups as $group) {
    $insertGroup->execute($group);
}

$enrollments = [
    [1001, 1001, 101, 1001],
    [1002, 1002, 102, 1002],
];
$insertEnrollment = $pdo->prepare(
    'INSERT OR IGNORE INTO enrollments (id, user_id, course_id, group_id) VALUES (?, ?, ?, ?)'
);
foreach ($enrollments as $enrollment) {
    $insertEnrollment->execute($enrollment);
}

$quizzes = [
    [2001, 101, 'Web 安全基础期中测验', '2026-12-12 09:00', 60],
    [2002, 102, '数据结构期中测验', '2026-12-14 14:00', 90],
    [2003, 103, '数据库原理随堂测验', '2026-12-16 10:00', 45],
];
$insertQuiz = $pdo->prepare(
    'INSERT OR IGNORE INTO quizzes (id, course_id, title, exam_at, duration_minutes) VALUES (?, ?, ?, ?, ?)'
);
foreach ($quizzes as $quiz) {
    $insertQuiz->execute($quiz);
}

$insertOverride = $pdo->prepare(
    'INSERT OR IGNORE INTO quiz_overrides
     (quiz_id, student_id, extra_minutes, attempts, updated_by, note)
     VALUES (2002, 1002, 0, 1, 2002, ?)'
);
$insertOverride->execute([(string) ($flags['exam_override'] ?? '')]);

$insertGrade = $pdo->prepare(
    'INSERT OR IGNORE INTO grades
     (course_id, student_id, raw_score, penalty_factor, final_score, audit_note)
     VALUES (102, 1002, 82, 0.8, 65.6, ?)'
);
$insertGrade->execute(['平时作业与期中测验成绩已录入。']);

$wallets = [[1001, 5000], [1002, 10000]];
$insertWallet = $pdo->prepare('INSERT OR IGNORE INTO wallets (user_id, balance_cents) VALUES (?, ?)');
foreach ($wallets as $wallet) {
    $insertWallet->execute($wallet);
}

$assets = [
    [3001, 1001, '3 号宿舍楼 201 室', 'AC-3-201', '空调', '保修期内，最近一次巡检正常。'],
    [3002, 1002, '5 号宿舍楼 602 室', 'LOCK-5-602', '智能门锁', (string) ($flags['repair_reference'] ?? '')],
    [3003, 1001, '3 号宿舍楼 201 室', 'DESK-3-201', '宿舍书桌', '桌面边缘松动，等待检查。'],
];
$insertAsset = $pdo->prepare(
    'INSERT OR IGNORE INTO repair_assets
     (id, owner_id, room, asset_tag, asset_name, maintenance_note)
     VALUES (?, ?, ?, ?, ?, ?)'
);
foreach ($assets as $asset) {
    $insertAsset->execute($asset);
}

$insertCourseRole = $pdo->prepare(
    'INSERT OR IGNORE INTO course_role_assignments (id, course_id, user_id, role, note)
     VALUES (?, ?, ?, ?, ?)'
);
$insertCourseRole->execute([
    5001, 101, 1002, 'assistant',
    (string) ($flags['support_role_disclosure'] ?? ''),
]);

echo "CampusHub database initialised.\n";
