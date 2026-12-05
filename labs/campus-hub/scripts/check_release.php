<?php
declare(strict_types=1);

$labRoot = dirname(__DIR__);
$repoRoot = dirname(__DIR__, 3);
$manifestPath = $labRoot . '/flags/releases/0.2.0.json';
$manifest = json_decode((string) file_get_contents($manifestPath), true);
if (!is_array($manifest) || ($manifest['version'] ?? '') !== '0.2.0') {
    fwrite(STDERR, "Invalid CampusHub release manifest.\n");
    exit(1);
}

$flags = $manifest['flags'] ?? [];
if (count($flags) !== 10 || count(array_unique($flags)) !== 10) {
    fwrite(STDERR, "CampusHub must contain ten unique Flags.\n");
    exit(1);
}
foreach ($flags as $name => $value) {
    if (!is_string($value) || !preg_match('/^TTP\{[a-z2-7]{16}\}$/', $value)) {
        fwrite(STDERR, "Invalid Flag format: " . $name . "\n");
        exit(1);
    }
}

$mapping = [
    'campus-sso-activation' => ['sso_activation', 'challenges/campus-sso-activation/统一身份认证.md'],
    'campus-email-verification' => ['email_verification', 'challenges/campus-email-verification/邮箱认证状态.md'],
    'cross-course-group' => ['course_group', 'challenges/cross-course-group/跨课程分组.md'],
    'exam-accommodation' => ['exam_override', 'challenges/exam-accommodation/考试安排.md'],
    'grade-recalculation' => ['grade_recalculation', 'challenges/grade-recalculation/成绩重新计算.md'],
    'campus-card-webhook' => ['card_webhook', 'challenges/campus-card-webhook/饭卡充值回调.md'],
    'campus-card-double-spend' => ['card_double_spend', 'challenges/campus-card-double-spend/饭卡余额结算.md'],
    'repair-ticket-reference' => ['repair_reference', 'challenges/repair-ticket-reference/宿舍报修.md'],
    'teacher-role-escalation' => ['role_escalation', 'challenges/teacher-role-escalation/助教权限.md'],
    'campus-support-role-disclosure' => ['support_role_disclosure', 'challenges/campus-support-role-disclosure/信息化服务台.md'],
];

foreach ($mapping as $slug => [$key, $relative]) {
    $path = $repoRoot . '/' . $relative;
    if (!is_file($path)) {
        fwrite(STDERR, "Missing Challenge file: " . $relative . "\n");
        exit(1);
    }
    $body = (string) file_get_contents($path);
    preg_match_all('/(?m)^answer: "([^"]+)"$/', $body, $matches);
    if (($matches[1] ?? []) !== [$flags[$key]]) {
        fwrite(STDERR, "Challenge answer does not match manifest: " . $slug . "\n");
        exit(1);
    }
}

echo "CampusHub release 0.2.0: ten Flags and ten Challenge answers verified.\n";
