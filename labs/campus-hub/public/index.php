<?php
declare(strict_types=1);

require_once __DIR__ . '/../app/bootstrap.php';
require_once __DIR__ . '/../app/sso.php';
require_once __DIR__ . '/../app/actions.php';

if (($_GET['sso'] ?? '') === 'authorize') {
    campus_sso_authorize();
}
if (($_GET['sso'] ?? '') === 'callback') {
    campus_sso_callback();
}

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    campus_handle_post();
}

function campus_header(string $title, ?array $user): void
{
    $flash = campus_take_flash();
    echo '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">';
    echo '<meta name="viewport" content="width=device-width, initial-scale=1">';
    echo '<title>' . campus_h($title) . ' - CampusHub</title>';
    echo '<link rel="stylesheet" href="/assets/app.css"></head><body>';
    echo '<header class="topbar"><div class="brand"><a href="/index.php">CampusHub <span>校园综合服务平台</span></a></div>';
    if ($user) {
        echo '<nav class="nav">';
        echo '<a href="/index.php?page=home">首页</a>';
        if ($user['role'] === 'student') {
            echo '<a href="/index.php?page=courses">选课中心</a>';
            echo '<a href="/index.php?page=exams">考试安排</a>';
            echo '<a href="/index.php?page=grades">成绩查询</a>';
            echo '<a href="/index.php?page=card">校园卡</a>';
            echo '<a href="/index.php?page=repairs">宿舍报修</a>';
        }
        if ($user['role'] === 'teacher') {
            echo '<a href="/index.php?page=teacher">教师工作台</a>';
            echo '<a href="/index.php?page=grades">成绩管理</a>';
        }
        if ($user['role'] === 'repair_staff') {
            echo '<a href="/index.php?page=repairs">维修工单</a>';
        }
        if ($user['role'] === 'admin') {
            echo '<a href="/index.php?page=admin">系统管理</a>';
        }
        if ($user['role'] === 'support_staff') {
            echo '<a href="/index.php?page=support_lookup">服务台查询</a>';
        }
        echo '<a href="/index.php?page=account">个人中心</a>';
        if (CAMPUS_APP_ID !== 'idp') {
            echo '<a href="/index.php?page=home&sso_context=idp">应用中心</a>';
        }
        echo '</nav><div class="userbox">';
        echo '<span>' . campus_h($user['display_name']) . '</span>';
        echo '<span class="role">' . campus_h(campus_role_label((string) $user['role'])) . '</span>';
        echo campus_form('logout');
        echo '<button class="link-button" type="submit">' .
            (CAMPUS_APP_ID === 'idp' ? '统一退出' : '退出当前应用') .
            '</button>' . campus_end_form();
        echo '</div>';
    } else {
        echo '<nav class="nav"><a href="/index.php?page=login">统一身份认证</a><a href="/index.php?page=register">新生注册</a></nav>';
    }
    echo '</header><main class="container">';
    if ($flash) {
        echo '<div class="notice ' . campus_h($flash['type']) . '">' . campus_h($flash['message']) . '</div>';
    }
}

function campus_footer(): void
{
    echo '</main><footer class="footer">CampusHub · 校园统一身份认证与综合服务平台</footer></body></html>';
}

function campus_page_title(string $eyebrow, string $title, string $description = ''): void
{
    echo '<div class="page-heading"><div class="eyebrow">' . campus_h($eyebrow) . '</div>';
    echo '<h1>' . campus_h($title) . '</h1>';
    if ($description !== '') {
        echo '<p>' . campus_h($description) . '</p>';
    }
    echo '</div>';
}

function campus_card(string $title, string $body, string $class = ''): void
{
    echo '<section class="card ' . campus_h($class) . '"><h2>' . campus_h($title) . '</h2>' . $body . '</section>';
}

function campus_home(array $user): void
{
    campus_page_title('校园服务门户', '你好，' . $user['display_name'], '统一身份认证已连接，以下是与你的身份相关的校园服务。');
    $cards = [];
    if ($user['role'] === 'student') {
        $cards = [
            ['选课中心', '查看本学期课程、选课结果和教学班信息。', 'courses'],
            ['考试安排', '查看考试时间及个人考试安排。', 'exams'],
            ['成绩查询', '查看课程成绩和成绩变更记录。', 'grades'],
            ['校园卡', '饭卡充值、消费记录和待确认支付。', 'card'],
            ['宿舍报修', '提交维修申请并跟踪工单状态。', 'repairs'],
        ];
    } elseif ($user['role'] === 'teacher') {
        $cards = [
            ['教师工作台', '课程分组、考试安排和课程成员管理。', 'teacher'],
            ['成绩管理', '查看课程成绩和成绩处理记录。', 'grades'],
            ['个人中心', '维护校园身份资料和联系邮箱。', 'account'],
        ];
    } elseif ($user['role'] === 'repair_staff') {
        $cards = [
            ['维修工单', '查看待处理报修申请并更新处理状态。', 'repairs'],
            ['个人中心', '查看个人账号和联系方式。', 'account'],
        ];
    } elseif ($user['role'] === 'support_staff') {
        $cards = [
            ['服务台查询', '核对校园账号状态和课程成员信息。', 'support_lookup'],
            ['个人中心', '查看服务台账号资料。', 'account'],
        ];
    } else {
        $cards = [
            ['系统管理', '查看用户、角色和关键业务记录。', 'admin'],
            ['个人中心', '维护系统管理员联系资料。', 'account'],
        ];
    }
    echo '<div class="grid">';
    foreach ($cards as [$title, $description, $page]) {
        echo '<a class="module-card" href="/index.php?page=' . campus_h($page) . '">';
        echo '<h2>' . campus_h($title) . '</h2><p>' . campus_h($description) . '</p><span>进入服务 →</span></a>';
    }
    echo '</div>';
}

function campus_login_page(): void
{
    campus_page_title('统一身份认证', '校园统一身份认证', '使用学号或统一身份账号登录校园综合服务平台。');
    echo '<div class="auth-layout"><section class="card auth-card">';
    echo campus_form('login');
    echo '<label>学号 / 统一身份账号<input name="identity" required autocomplete="username"></label>';
    echo '<label>密码<input name="password" type="password" required autocomplete="current-password"></label>';
    echo '<button type="submit">登录</button>' . campus_end_form();
    echo '<p class="muted">首次使用？<a href="/index.php?page=register">新生账号注册</a></p>';
    echo '</section><aside class="card side-note"><h2>校园服务说明</h2><p>学生、教师和校园管理人员使用同一身份入口。登录后，系统会根据账号角色显示对应服务。</p><p>忘记密码请联系信息化办公室。</p></aside></div>';
}

function campus_register_page(): void
{
    campus_page_title('新生服务', '新生账号注册', '提交学号、校园邮箱和登录密码，创建统一身份认证账号。');
    echo '<section class="card narrow">';
    echo '<form id="register-form" method="post" action="/index.php">';
    echo '<input type="hidden" name="action" value="register">' . campus_csrf_field();
    echo '<label>学号<input name="student_no" required placeholder="例如：20270001"></label>';
    echo '<label>姓名<input name="display_name" required></label>';
    echo '<label>校园邮箱<input name="email" type="email" required></label>';
    echo '<label>设置密码<input name="password" type="password" minlength="8" required></label>';
    echo '<button type="submit">提交注册</button></form>';
    echo '<div id="register-result" class="muted"></div></section>';
    echo '<script>
    document.getElementById("register-form").addEventListener("submit", async function (event) {
      event.preventDefault();
      const response = await fetch("/index.php", {method:"POST", body:new FormData(this)});
      const result = await response.json();
      document.getElementById("register-result").textContent = result.message || "提交完成";
      if (result.ok) { this.reset(); }
    });
    </script>';
}

function campus_activate_page(): void
{
    campus_page_title('账号激活', '完成统一身份认证', '输入学号和激活信息，完成新生账号激活。');
    echo '<section class="card narrow">';
    echo campus_form('activate_account');
    echo '<label>学号<input name="student_no" required></label>';
    echo '<label>激活码<input name="activation_key" required></label>';
    echo '<button type="submit">激活账号</button>' . campus_end_form();
    echo '</section>';
}

function campus_account_page(array $user): void
{
    $pdo = campus_db();
    campus_page_title('个人中心', '个人资料与身份认证', '查看校园身份信息并维护联系邮箱。');
    echo '<div class="grid two">';
    echo '<section class="card"><h2>基本资料</h2><dl class="details">';
    foreach (['display_name' => '姓名', 'student_no' => '学号 / 工号', 'username' => '统一身份账号', 'role' => '账号角色', 'department' => '所属院系'] as $key => $label) {
        $value = $key === 'role' ? campus_role_label((string) $user[$key]) : $user[$key];
        echo '<dt>' . campus_h($label) . '</dt><dd>' . campus_h($value) . '</dd>';
    }
    echo '<dt>校园邮箱</dt><dd>' . campus_h($user['email']) . '</dd>';
    echo '<dt>邮箱认证</dt><dd>' . ((int) $user['email_verified'] === 1 ? '<span class="status ok">已认证</span>' : '<span class="status warn">待认证</span>') . '</dd>';
    echo '</dl></section>';
    echo '<section class="card"><h2>修改联系邮箱</h2>';
    echo campus_form('change_email');
    echo '<label>新邮箱<input type="email" name="email" value="' . campus_h($user['email']) . '" required></label>';
    echo '<button type="submit">保存邮箱</button>' . campus_end_form();
    echo '<p class="muted small">修改邮箱后，系统会更新账号资料。</p></section></div>';

    $events = $pdo->prepare('SELECT * FROM identity_events WHERE user_id = ? ORDER BY id DESC');
    $events->execute([(int) $user['id']]);
    $rows = $events->fetchAll();
    echo '<section class="card section"><h2>身份认证记录</h2>';
    if (!$rows) {
        echo '<p class="muted">暂无认证变更记录。</p>';
    } else {
        echo '<table><thead><tr><th>时间</th><th>事件</th><th>记录</th></tr></thead><tbody>';
        foreach ($rows as $row) {
            echo '<tr><td>' . campus_h($row['created_at']) . '</td><td>' . campus_h(campus_identity_event_label((string) $row['event_type'])) . '</td><td>' . campus_h($row['note']) . '</td></tr>';
        }
        echo '</tbody></table>';
    }
    echo '</section>';
}

function campus_courses_page(array $user): void
{
    $pdo = campus_db();
    campus_page_title('学生服务', '选课中心', '查看本学期开放课程和个人选课结果。');
    $courses = $pdo->query(
        'SELECT c.*, u.display_name AS teacher_name,
         (SELECT COUNT(*) FROM enrollments e WHERE e.course_id = c.id) AS enrolled_count
         FROM courses c JOIN users u ON u.id = c.teacher_id ORDER BY c.course_code'
    )->fetchAll();
    $my = $pdo->prepare(
        'SELECT e.*, c.course_code, c.title, c.credits, g.group_name, g.student_note
         FROM enrollments e JOIN courses c ON c.id = e.course_id
         LEFT JOIN course_groups g ON g.id = e.group_id
         WHERE e.user_id = ? ORDER BY c.course_code'
    );
    $my->execute([(int) $user['id']]);
    echo '<section class="card"><h2>我的课程</h2>';
    $enrollments = $my->fetchAll();
    if (!$enrollments) {
        echo '<p class="muted">当前尚未选课。</p>';
    } else {
        echo '<table><thead><tr><th>课程</th><th>学分</th><th>教学班</th><th>备注</th></tr></thead><tbody>';
        foreach ($enrollments as $row) {
            echo '<tr><td>' . campus_h($row['course_code'] . ' ' . $row['title']) . '</td>';
            echo '<td>' . campus_h($row['credits']) . '</td>';
            echo '<td>' . campus_h($row['group_name'] ?: '待分组') . '</td>';
            echo '<td>' . campus_h($row['student_note'] ?? '') . '</td></tr>';
        }
        echo '</tbody></table>';
    }
    echo '</section><section class="card section"><h2>开放课程</h2><table><thead><tr><th>课程</th><th>教师</th><th>院系</th><th>人数</th><th>操作</th></tr></thead><tbody>';
    foreach ($courses as $course) {
        echo '<tr><td><strong><a href="/index.php?page=course&id=' . campus_h($course['id']) . '">' . campus_h($course['course_code']) . '</a></strong><br>' . campus_h($course['title']) . '<br><span class="muted small">课程编号：' . campus_h($course['id']) . '</span></td>';
        echo '<td>' . campus_h($course['teacher_name']) . '</td><td>' . campus_h($course['department']) . '</td>';
        echo '<td>' . campus_h($course['enrolled_count']) . ' / ' . campus_h($course['capacity']) . '</td><td>';
        echo campus_form('enroll_course');
        echo '<input type="hidden" name="course_id" value="' . campus_h($course['id']) . '"><button class="secondary" type="submit">选课</button>' . campus_end_form();
        echo '</td></tr>';
    }
    echo '</tbody></table></section>';
}

function campus_course_page(array $user): void
{
    $pdo = campus_db();
    $courseId = (int) ($_GET['id'] ?? 0);
    $statement = $pdo->prepare(
        'SELECT c.*, u.display_name AS teacher_name FROM courses c
         JOIN users u ON u.id = c.teacher_id WHERE c.id = ?'
    );
    $statement->execute([$courseId]);
    $course = $statement->fetch();
    if (!$course) {
        http_response_code(404);
        echo '<section class="card"><h1>课程不存在</h1></section>';
        return;
    }
    campus_page_title('课程信息', $course['course_code'] . ' · ' . $course['title'], $course['description']);
    echo '<section class="card"><dl class="details"><dt>授课教师</dt><dd>' . campus_h($course['teacher_name']) . '</dd>';
    echo '<dt>开课院系</dt><dd>' . campus_h($course['department']) . '</dd>';
    echo '<dt>课程编号</dt><dd>' . campus_h($course['id']) . '</dd>';
    echo '<dt>学期</dt><dd>' . campus_h($course['semester']) . '</dd></dl></section>';
    $groups = $pdo->prepare(
        'SELECT g.*, c.course_code FROM course_groups g JOIN courses c ON c.id = g.course_id WHERE g.course_id = ?'
    );
    $groups->execute([$courseId]);
    echo '<section class="card section"><h2>教学分组</h2><table><thead><tr><th>分组编号</th><th>分组名称</th><th>所属课程</th></tr></thead><tbody>';
    foreach ($groups->fetchAll() as $group) {
        echo '<tr><td>' . campus_h($group['id']) . '</td><td>' . campus_h($group['group_name']) . '</td><td>' . campus_h($group['course_code']) . '</td></tr>';
    }
    echo '</tbody></table></section>';
    $quizzes = $pdo->prepare(
        'SELECT q.*, c.course_code FROM quizzes q JOIN courses c ON c.id = q.course_id WHERE q.course_id = ?'
    );
    $quizzes->execute([$courseId]);
    echo '<section class="card section"><h2>考试与测验</h2><table><thead><tr><th>测验编号</th><th>名称</th><th>考试时间</th><th>时长</th></tr></thead><tbody>';
    foreach ($quizzes->fetchAll() as $quiz) {
        echo '<tr><td>' . campus_h($quiz['id']) . '</td><td>' . campus_h($quiz['title']) . '</td><td>' . campus_h($quiz['exam_at']) . '</td><td>' . campus_h($quiz['duration_minutes']) . ' 分钟</td></tr>';
    }
    echo '</tbody></table></section>';
}

function campus_exams_page(array $user): void
{
    $pdo = campus_db();
    campus_page_title('学生服务', '考试安排', '查看课程考试时间和个人考试安排。');
    $statement = $pdo->prepare(
        'SELECT q.*, c.course_code, c.title AS course_title, o.extra_minutes, o.attempts, o.note
         FROM quizzes q JOIN courses c ON c.id = q.course_id
         JOIN enrollments e ON e.course_id = q.course_id AND e.user_id = ?
         LEFT JOIN quiz_overrides o ON o.quiz_id = q.id AND o.student_id = ?
         ORDER BY q.exam_at'
    );
    $statement->execute([(int) $user['id'], (int) $user['id']]);
    $rows = $statement->fetchAll();
    echo '<section class="card"><table><thead><tr><th>课程</th><th>考试</th><th>时长</th><th>个人安排</th><th>测验编号</th></tr></thead><tbody>';
    foreach ($rows as $row) {
        echo '<tr><td>' . campus_h($row['course_code'] . ' ' . $row['course_title']) . '</td>';
        echo '<td>' . campus_h($row['exam_at']) . '</td><td>' . campus_h($row['duration_minutes']) . ' 分钟</td>';
        $override = $row['extra_minutes'] !== null
            ? '额外时间 ' . $row['extra_minutes'] . ' 分钟；可尝试 ' . $row['attempts'] . ' 次。' . $row['note']
            : '按课程统一安排';
        echo '<td>' . campus_h($override) . '</td><td>' . campus_h($row['id']) . '</td></tr>';
    }
    echo '</tbody></table></section>';
}

function campus_grades_page(array $user): void
{
    $pdo = campus_db();
    campus_page_title('教务服务', '成绩查询', '查看课程成绩及成绩处理记录。');
    if ($user['role'] === 'teacher' || $user['role'] === 'admin') {
        $statement = $pdo->prepare(
            'SELECT g.*, c.course_code, c.title, u.display_name AS student_name
             FROM grades g JOIN courses c ON c.id = g.course_id
             JOIN users u ON u.id = g.student_id
             WHERE c.teacher_id = ? OR ? = ? ORDER BY c.course_code'
        );
        $statement->execute([(int) $user['id'], $user['role'], 'admin']);
    } else {
        $statement = $pdo->prepare(
            'SELECT g.*, c.course_code, c.title, u.display_name AS student_name
             FROM grades g JOIN courses c ON c.id = g.course_id
             JOIN users u ON u.id = g.student_id
             WHERE g.student_id = ? ORDER BY c.course_code'
        );
        $statement->execute([(int) $user['id']]);
    }
    $rows = $statement->fetchAll();
    echo '<section class="card"><table><thead><tr><th>课程</th><th>学生</th><th>原始成绩</th><th>最终成绩</th><th>处理说明</th></tr></thead><tbody>';
    foreach ($rows as $row) {
        echo '<tr><td>' . campus_h($row['course_code'] . ' ' . $row['title']) . '</td>';
        echo '<td>' . campus_h($row['student_name']) . '</td><td>' . campus_h($row['raw_score']) . '</td>';
        echo '<td><strong>' . campus_h(number_format((float) $row['final_score'], 1)) . '</strong></td>';
        echo '<td>' . campus_h($row['audit_note']) . '</td></tr>';
    }
    echo '</tbody></table></section>';
    if ($user['role'] === 'student') {
        echo '<section class="card section"><h2>成绩复核申请</h2><p class="muted small">如对成绩有疑问，可以提交复核申请。</p>';
        echo campus_form('recalculate_grades');
        echo '<label>选择课程<select name="course_id">';
        foreach ($rows as $gradeRow) {
            echo '<option value="' . campus_h($gradeRow['course_id']) . '">' . campus_h($gradeRow['course_code'] . ' ' . $gradeRow['title']) . '</option>';
        }
        echo '</select></label><button class="secondary" type="submit">提交复核申请</button>' . campus_end_form() . '</section>';
    }
    if ($user['role'] === 'admin') {
        $logs = $pdo->query(
            'SELECT l.*, c.title AS course_title, u.display_name AS actor_name
             FROM grade_recalc_logs l JOIN courses c ON c.id = l.course_id
             JOIN users u ON u.id = l.actor_id ORDER BY l.id DESC'
        )->fetchAll();
    } elseif ($user['role'] === 'teacher') {
        $logStatement = $pdo->prepare(
            'SELECT l.*, c.title AS course_title, u.display_name AS actor_name
             FROM grade_recalc_logs l JOIN courses c ON c.id = l.course_id
             JOIN users u ON u.id = l.actor_id
             WHERE c.teacher_id = ? ORDER BY l.id DESC'
        );
        $logStatement->execute([(int) $user['id']]);
        $logs = $logStatement->fetchAll();
    } else {
        $logStatement = $pdo->prepare(
            'SELECT l.*, c.title AS course_title, u.display_name AS actor_name
             FROM grade_recalc_logs l JOIN courses c ON c.id = l.course_id
             JOIN users u ON u.id = l.actor_id
             WHERE l.actor_id = ? ORDER BY l.id DESC'
        );
        $logStatement->execute([(int) $user['id']]);
        $logs = $logStatement->fetchAll();
    }
    echo '<section class="card section"><h2>成绩处理记录</h2>';
    if (!$logs) {
        echo '<p class="muted">暂无重新计算记录。</p>';
    } else {
        echo '<table><thead><tr><th>课程</th><th>操作人</th><th>时间</th><th>记录</th></tr></thead><tbody>';
        foreach ($logs as $log) {
            echo '<tr><td>' . campus_h($log['course_title']) . '</td><td>' . campus_h($log['actor_name']) . '</td><td>' . campus_h($log['created_at']) . '</td><td>' . campus_h($log['note']) . '</td></tr>';
        }
        echo '</tbody></table>';
    }
    echo '</section>';
}

function campus_card_page(array $user): void
{
    $pdo = campus_db();
    $walletStatement = $pdo->prepare('SELECT balance_cents FROM wallets WHERE user_id = ?');
    $walletStatement->execute([(int) $user['id']]);
    $balance = (int) $walletStatement->fetchColumn();
    campus_page_title('校园生活', '校园卡服务', '饭卡充值、食堂消费和交易记录。');
    echo '<div class="grid two"><section class="card balance-card"><div class="muted">当前可用余额</div><div class="balance">' . campus_money($balance) . '</div><p>校园卡账号：' . campus_h($user['student_no']) . '</p></section>';
    echo '<section class="card"><h2>校园卡充值</h2>';
    echo campus_form('create_topup');
    echo '<label>充值金额<select name="amount_cents"><option value="1000">¥10.00</option><option value="2000">¥20.00</option><option value="5000">¥50.00</option></select></label>';
    echo '<button type="submit">创建充值订单</button>' . campus_end_form();
    echo '</section></div>';

    $order = null;
    if (!empty($_GET['order'])) {
        $statement = $pdo->prepare('SELECT * FROM topup_orders WHERE order_no = ? AND user_id = ?');
        $statement->execute([(string) $_GET['order'], (int) $user['id']]);
        $order = $statement->fetch() ?: null;
    }
    if ($order) {
        echo '<section class="card section"><h2>充值订单 ' . campus_h($order['order_no']) . '</h2>';
        echo '<p>金额：<strong>' . campus_money((int) $order['amount_cents']) . '</strong>　状态：' . campus_h(campus_order_status_label((string) $order['status'])) . '</p>';
        echo '<p class="muted small">网关流水号：' . campus_h($order['gateway_txn_id']) . '</p>';
        if ($order['status'] === 'pending') {
            echo campus_form('simulate_topup');
            echo '<input type="hidden" name="order_no" value="' . campus_h($order['order_no']) . '">';
            echo '<button class="secondary" type="submit">模拟完成支付</button>' . campus_end_form();
        }
        echo '</section>';
    }

    echo '<section class="card section"><h2>食堂消费</h2><p>食堂月度套餐：' . campus_money(8000) . '</p>';
    echo '<p class="muted small">支付分为申请和确认两个步骤。申请阶段会检查当前余额并生成待确认支付。</p>';
    echo campus_form('prepare_card_payment');
    echo '<button type="submit">申请支付食堂套餐</button>' . campus_end_form();
    $intents = $pdo->prepare('SELECT * FROM card_payment_intents WHERE user_id = ? ORDER BY id DESC');
    $intents->execute([(int) $user['id']]);
    $intentRows = $intents->fetchAll();
    if ($intentRows) {
        echo '<table class="section-table"><thead><tr><th>支付单</th><th>金额</th><th>授权时余额</th><th>状态</th><th>操作</th></tr></thead><tbody>';
        foreach ($intentRows as $intent) {
            echo '<tr><td>#' . campus_h($intent['id']) . '</td><td>' . campus_money((int) $intent['amount_cents']) . '</td>';
            echo '<td>' . campus_money((int) $intent['balance_snapshot_cents']) . '</td><td>' . campus_h(campus_payment_status_label((string) $intent['status'])) . '</td><td>';
            if ($intent['status'] === 'authorized') {
                echo campus_form('settle_card_payment');
                echo '<input type="hidden" name="intent_id" value="' . campus_h($intent['id']) . '"><button class="secondary" type="submit">确认结算</button>' . campus_end_form();
            } else {
                echo '—';
            }
            echo '</td></tr>';
        }
        echo '</tbody></table>';
    }
    echo '</section>';

    $transactions = $pdo->prepare('SELECT * FROM wallet_transactions WHERE user_id = ? ORDER BY id DESC');
    $transactions->execute([(int) $user['id']]);
    echo '<section class="card section"><h2>校园卡交易记录</h2><table><thead><tr><th>时间</th><th>类型</th><th>金额</th><th>参考编号</th><th>说明</th></tr></thead><tbody>';
    foreach ($transactions->fetchAll() as $transaction) {
        echo '<tr><td>' . campus_h($transaction['created_at']) . '</td><td>' . campus_h(campus_transaction_type_label((string) $transaction['transaction_type'])) . '</td>';
        echo '<td>' . campus_money((int) $transaction['amount_cents']) . '</td><td>' . campus_h($transaction['reference']) . '</td>';
        echo '<td>' . campus_h($transaction['note']) . '</td></tr>';
    }
    echo '</tbody></table></section>';
}

function campus_repairs_page(array $user): void
{
    $pdo = campus_db();
    campus_page_title('后勤服务', $user['role'] === 'repair_staff' ? '维修工单中心' : '宿舍报修', '提交报修申请，查看工单进度和维修记录。');

    if ($user['role'] === 'student') {
        $assets = $pdo->prepare('SELECT * FROM repair_assets WHERE owner_id = ? ORDER BY id');
        $assets->execute([(int) $user['id']]);
        echo '<section class="card"><h2>提交报修</h2>';
        echo campus_form('create_repair');
        echo '<label>报修设备<select name="asset_id" required>';
        foreach ($assets->fetchAll() as $asset) {
            echo '<option value="' . campus_h($asset['id']) . '">' . campus_h($asset['asset_tag'] . ' · ' . $asset['room'] . ' · ' . $asset['asset_name']) . '</option>';
        }
        echo '</select></label><label>故障标题<input name="title" required></label>';
        echo '<label>故障描述<textarea name="description" rows="3" required></textarea></label>';
        echo '<button type="submit">提交报修</button>' . campus_end_form() . '</section>';
    }

    if ($user['role'] === 'repair_staff' || $user['role'] === 'admin') {
        $tickets = $pdo->query(
            'SELECT t.*, u.display_name AS student_name, a.asset_tag, a.asset_name, a.room
             FROM repair_tickets t JOIN users u ON u.id = t.student_id
             JOIN repair_assets a ON a.id = t.asset_id ORDER BY t.id DESC'
        )->fetchAll();
    } else {
        $statement = $pdo->prepare(
            'SELECT t.*, u.display_name AS student_name, a.asset_tag, a.asset_name, a.room
             FROM repair_tickets t JOIN users u ON u.id = t.student_id
             JOIN repair_assets a ON a.id = t.asset_id
             WHERE t.student_id = ? ORDER BY t.id DESC'
        );
        $statement->execute([(int) $user['id']]);
        $tickets = $statement->fetchAll();
    }

    echo '<section class="card section"><h2>' . ($user['role'] === 'student' ? '我的报修记录' : '工单列表') . '</h2>';
    if (!$tickets) {
        echo '<p class="muted">暂无报修工单。</p>';
    } else {
        echo '<table><thead><tr><th>工单</th><th>申请人</th><th>设备</th><th>位置</th><th>状态</th><th>操作</th></tr></thead><tbody>';
        foreach ($tickets as $ticket) {
            echo '<tr><td>#' . campus_h($ticket['id']) . ' ' . campus_h($ticket['title']) . '</td>';
            echo '<td>' . campus_h($ticket['student_name']) . '</td>';
            echo '<td>' . campus_h($ticket['asset_tag'] . ' ' . $ticket['asset_name']) . '</td>';
            echo '<td>' . campus_h($ticket['room']) . '</td><td>' . campus_h(campus_repair_status_label((string) $ticket['status'])) . '</td>';
            echo '<td><a href="/index.php?page=repair_detail&id=' . campus_h($ticket['id']) . '">查看</a>';
            if ($user['role'] === 'repair_staff' || $user['role'] === 'admin') {
                echo campus_form('update_repair', 'class="inline-form"');
                echo '<input type="hidden" name="ticket_id" value="' . campus_h($ticket['id']) . '">';
                echo '<select name="status"><option value="processing">处理中</option><option value="completed">已完成</option></select>';
                echo '<button class="small-button" type="submit">更新</button>' . campus_end_form();
            }
            echo '</td></tr>';
        }
        echo '</tbody></table>';
    }
    echo '</section>';
}

function campus_repair_detail_page(array $user): void
{
    $pdo = campus_db();
    $ticketId = (int) ($_GET['id'] ?? 0);
    if ($user['role'] === 'repair_staff' || $user['role'] === 'admin') {
        $statement = $pdo->prepare(
            'SELECT t.*, u.display_name AS student_name, u.student_no,
             a.room AS asset_room, a.asset_tag, a.asset_name, a.maintenance_note AS asset_maintenance_note
             FROM repair_tickets t JOIN users u ON u.id = t.student_id
             JOIN repair_assets a ON a.id = t.asset_id WHERE t.id = ?'
        );
        $statement->execute([$ticketId]);
    } else {
        $statement = $pdo->prepare(
            'SELECT t.*, u.display_name AS student_name, u.student_no,
             a.room AS asset_room, a.asset_tag, a.asset_name, a.maintenance_note AS asset_maintenance_note
             FROM repair_tickets t JOIN users u ON u.id = t.student_id
             JOIN repair_assets a ON a.id = t.asset_id
             WHERE t.id = ? AND t.student_id = ?'
        );
        $statement->execute([$ticketId, (int) $user['id']]);
    }
    $ticket = $statement->fetch();
    if (!$ticket) {
        http_response_code(404);
        echo '<section class="card"><h1>工单不存在</h1></section>';
        return;
    }
    campus_page_title('维修工单', '工单详情 #' . $ticket['id'], '查看报修内容、关联设备和处理状态。');
    echo '<section class="card"><dl class="details">';
    foreach ([
        'student_name' => '申请人',
        'student_no' => '学号',
        'asset_tag' => '设备编号',
        'asset_name' => '设备名称',
        'asset_room' => '设备位置',
        'title' => '报修标题',
        'description' => '故障描述',
        'status' => '处理状态',
        'asset_maintenance_note' => '设备维护备注',
    ] as $key => $label) {
        echo '<dt>' . campus_h($label) . '</dt><dd>' . campus_h($ticket[$key]) . '</dd>';
    }
    echo '</dl><p><a href="/index.php?page=repairs">返回工单列表</a></p></section>';
}

function campus_teacher_page(array $user): void
{
    $pdo = campus_db();
    campus_page_title('教师工作台', '教学管理', '管理本人课程的学生分组、考试安排和课程成员。');
    $courses = $pdo->prepare('SELECT * FROM courses WHERE teacher_id = ? ORDER BY course_code');
    $courses->execute([(int) $user['id']]);
    $courseRows = $courses->fetchAll();
    $students = $pdo->query("SELECT id, display_name, student_no FROM users WHERE role = 'student' ORDER BY student_no")->fetchAll();
    $groups = $pdo->query('SELECT g.*, c.course_code, c.title AS course_title FROM course_groups g JOIN courses c ON c.id = g.course_id ORDER BY g.id')->fetchAll();
    $quizzes = $pdo->query('SELECT q.*, c.course_code, c.title AS course_title FROM quizzes q JOIN courses c ON c.id = q.course_id ORDER BY q.id')->fetchAll();

    echo '<section class="card"><h2>我的课程</h2><table><thead><tr><th>课程编号</th><th>课程名称</th><th>课程 ID</th><th>院系</th></tr></thead><tbody>';
    foreach ($courseRows as $course) {
        echo '<tr><td>' . campus_h($course['course_code']) . '</td><td>' . campus_h($course['title']) . '</td>';
        echo '<td>' . campus_h($course['id']) . '</td><td>' . campus_h($course['department']) . '</td></tr>';
    }
    echo '</tbody></table></section>';

    echo '<div class="grid two section"><section class="card"><h2>学生分组管理</h2>';
    echo campus_form('assign_group');
    echo '<label>本人课程<select name="course_id">';
    foreach ($courseRows as $course) {
        echo '<option value="' . campus_h($course['id']) . '">' . campus_h($course['course_code'] . ' ' . $course['title']) . '</option>';
    }
    echo '</select></label><label>学生<select name="student_id">';
    foreach ($students as $student) {
        echo '<option value="' . campus_h($student['id']) . '">' . campus_h($student['student_no'] . ' ' . $student['display_name']) . '</option>';
    }
    echo '</select></label><label>教学分组<select name="group_id">';
    foreach ($groups as $group) {
        if (in_array((int) $group['course_id'], array_map(static fn($c) => (int) $c['id'], $courseRows), true)) {
            echo '<option value="' . campus_h($group['id']) . '">' . campus_h($group['group_name']) . ' (' . campus_h($group['course_code']) . ')</option>';
        }
    }
    echo '</select></label><button type="submit">保存分组</button>' . campus_end_form() . '</section>';

    echo '<section class="card"><h2>考试特殊安排</h2>';
    echo campus_form('set_exam_override');
    echo '<label>本人课程<select name="course_id">';
    foreach ($courseRows as $course) {
        echo '<option value="' . campus_h($course['id']) . '">' . campus_h($course['course_code'] . ' ' . $course['title']) . '</option>';
    }
    echo '</select></label><label>测验<select name="quiz_id">';
    foreach ($quizzes as $quiz) {
        if (in_array((int) $quiz['course_id'], array_map(static fn($c) => (int) $c['id'], $courseRows), true)) {
            echo '<option value="' . campus_h($quiz['id']) . '">' . campus_h($quiz['title']) . ' (' . campus_h($quiz['course_code']) . ')</option>';
        }
    }
    echo '</select></label><label>学生<select name="student_id">';
    foreach ($students as $student) {
        echo '<option value="' . campus_h($student['id']) . '">' . campus_h($student['student_no'] . ' ' . $student['display_name']) . '</option>';
    }
    echo '</select></label><label>额外考试时间（分钟）<input type="number" name="extra_minutes" value="30" min="0" max="240"></label>';
    echo '<label>允许尝试次数<input type="number" name="attempts" value="2" min="1" max="10"></label>';
    echo '<button type="submit">保存考试安排</button>' . campus_end_form() . '</section></div>';

    echo '<section class="card section"><h2>课程成员角色设置</h2>';
    echo '<p class="muted small">为课程成员设置课程助教或学生身份。</p>';
    echo campus_form('change_role');
    echo '<label>本人课程<select name="course_id">';
    foreach ($courseRows as $course) {
        echo '<option value="' . campus_h($course['id']) . '">' . campus_h($course['course_code'] . ' ' . $course['title']) . '</option>';
    }
    echo '</select></label><label>课程成员<select name="target_user_id">';
    foreach ($students as $student) {
        echo '<option value="' . campus_h($student['id']) . '">' . campus_h($student['student_no'] . ' ' . $student['display_name']) . '</option>';
    }
    echo '</select></label><label>角色<select name="role"><option value="student">学生</option><option value="teacher">课程助教</option></select></label>';
    echo '<button type="submit">保存成员角色</button>' . campus_end_form() . '</section>';
}

function campus_support_lookup_page(array $user): void
{
    $pdo = campus_db();
    campus_page_title('信息化服务台', '课程成员查询', '根据学号、统一身份账号或校园邮箱查询账号状态及课程角色。');

    $type = (string) ($_GET['type'] ?? 'username');
    $identifier = trim((string) ($_GET['identifier'] ?? ''));
    $columns = [
        'username' => 'username',
        'email' => 'email',
        'student_no' => 'student_no',
        'id' => 'id',
    ];

    echo '<section class="card narrow"><h2>账号查询</h2>';
    echo '<form method="get" action="/index.php">';
    echo '<input type="hidden" name="page" value="support_lookup">';
    echo '<label>查询字段<select name="type">';
    echo '<option value="username"' . ($type === 'username' ? ' selected' : '') . '>统一身份账号</option>';
    echo '<option value="email"' . ($type === 'email' ? ' selected' : '') . '>校园邮箱</option>';
    echo '<option value="student_no"' . ($type === 'student_no' ? ' selected' : '') . '>学号 / 工号</option>';
    echo '<option value="id"' . ($type === 'id' ? ' selected' : '') . '>用户编号</option>';
    echo '</select></label>';
    echo '<label>查询内容<input name="identifier" value="' . campus_h($identifier) . '" required></label>';
    echo '<button type="submit">查询账号</button></form>';

    if ($identifier === '') {
        echo '<p class="muted">请输入查询条件。</p></section>';
        return;
    }
    if (!isset($columns[$type])) {
        echo '<p class="muted">查询字段无效。</p></section>';
        return;
    }

    $statement = $pdo->prepare(
        'SELECT id, student_no, display_name, email, role, active
         FROM users WHERE ' . $columns[$type] . ' = ? AND active = 1 LIMIT 1'
    );
    $statement->execute([$type === 'id' ? (int) $identifier : $identifier]);
    $target = $statement->fetch();
    if (!$target) {
        echo '<p class="notice error">未找到该账号或账号尚未激活。</p></section>';
        return;
    }

    echo '<p class="notice success">查询结果：账号存在且处于激活状态。</p>';
    echo '<p class="muted small">为避免普通用户读取个人资料，基础查询仅返回账号状态。</p>';
    echo '</section>';

    $roleQuery = 'SELECT c.course_code, c.title, r.role, r.note
                  FROM course_role_assignments r
                  JOIN courses c ON c.id = r.course_id
                  WHERE r.user_id = ?';
    $params = [(int) $target['id']];
    if ($user['role'] === 'teacher') {
        $roleQuery .= ' AND c.teacher_id = ?';
        $params[] = (int) $user['id'];
    } elseif (!in_array($user['role'], ['admin', 'support_staff'], true)) {
        // Ordinary learners receive no course-role rows, but the account lookup above remains reachable.
        $roleQuery .= ' AND 1 = 0';
    }
    $roleQuery .= ' ORDER BY c.course_code';
    $roles = $pdo->prepare($roleQuery);
    $roles->execute($params);
    $rows = $roles->fetchAll();

    echo '<section class="card section"><h2>课程角色信息</h2>';
    if (!$rows) {
        echo '<p class="muted">当前查询身份没有可查看的课程角色信息。</p>';
    } else {
        echo '<table><thead><tr><th>课程</th><th>课程角色</th><th>备注</th></tr></thead><tbody>';
        foreach ($rows as $row) {
            echo '<tr><td>' . campus_h($row['course_code'] . ' ' . $row['title']) . '</td>';
            echo '<td>' . campus_h(campus_course_role_label((string) $row['role'])) . '</td>';
            echo '<td>' . campus_h($row['note']) . '</td></tr>';
        }
        echo '</tbody></table>';
    }
    echo '</section>';
}

function campus_admin_page(array $user): void
{
    campus_require_role(['admin']);
    $pdo = campus_db();
    campus_page_title('系统管理', '校园系统管理中心', '管理账号、角色和关键业务记录。');
    $users = $pdo->query('SELECT id, student_no, display_name, email, role, department, active, email_verified FROM users ORDER BY id')->fetchAll();
    echo '<section class="card"><h2>用户与角色</h2><table><thead><tr><th>学号 / 工号</th><th>姓名</th><th>邮箱</th><th>角色</th><th>账号状态</th></tr></thead><tbody>';
    foreach ($users as $row) {
        echo '<tr><td>' . campus_h($row['student_no']) . '</td><td>' . campus_h($row['display_name']) . '</td>';
        echo '<td>' . campus_h($row['email']) . '</td><td>' . campus_h(campus_role_label((string) $row['role'])) . '</td>';
        echo '<td>' . ((int) $row['active'] === 1 ? '正常' : '待激活') . ' / ' . ((int) $row['email_verified'] === 1 ? '邮箱已认证' : '邮箱待认证') . '</td></tr>';
    }
    echo '</tbody></table></section>';
    $logs = $pdo->query(
        'SELECT r.*, t.display_name AS target_name, a.display_name AS actor_name
         FROM role_audit_logs r JOIN users t ON t.id = r.target_user_id
         JOIN users a ON a.id = r.actor_id ORDER BY r.id DESC'
    )->fetchAll();
    echo '<section class="card section"><h2>角色变更记录</h2>';
    if (!$logs) {
        echo '<p class="muted">暂无角色变更记录。</p>';
    } else {
        echo '<table><thead><tr><th>目标用户</th><th>操作人</th><th>原角色</th><th>新角色</th><th>记录</th></tr></thead><tbody>';
        foreach ($logs as $log) {
            echo '<tr><td>' . campus_h($log['target_name']) . '</td><td>' . campus_h($log['actor_name']) . '</td>';
            echo '<td>' . campus_h(campus_role_label((string) $log['old_role'])) . '</td><td>' . campus_h(campus_role_label((string) $log['new_role'])) . '</td><td>' . campus_h($log['note']) . '</td></tr>';
        }
        echo '</tbody></table>';
    }
    echo '</section>';
}

$user = campus_current_user();
$page = (string) ($_GET['page'] ?? 'home');

if (!$user && CAMPUS_APP_ID !== 'idp') {
    campus_sso_start();
}

if ($page === 'login' || $page === 'register' || $page === 'activate') {
    campus_header($page === 'login' ? '统一身份认证' : ($page === 'register' ? '新生注册' : '账号激活'), $user);
    if ($page === 'login') {
        campus_login_page();
    } elseif ($page === 'register') {
        campus_register_page();
    } else {
        campus_activate_page();
    }
    campus_footer();
    exit;
}

if (!$user) {
    campus_redirect('login');
}

if ($page !== 'account' && $page !== 'home' && (int) $user['active'] !== 1) {
    campus_redirect('activate');
}

// These lookups run before the shared page header sends response headers.
if ($page === 'support_lookup' && !empty($_GET['identifier'])) {
    $lookupType = (string) ($_GET['type'] ?? 'username');
    $lookupColumns = ['username' => 'username', 'email' => 'email', 'student_no' => 'student_no', 'id' => 'id'];
    if (isset($lookupColumns[$lookupType])) {
        $lookupCheck = campus_db()->prepare(
            'SELECT 1 FROM users WHERE ' . $lookupColumns[$lookupType] . ' = ? AND active = 1 LIMIT 1'
        );
        $lookupCheck->execute([
            $lookupType === 'id' ? (int) $_GET['identifier'] : (string) $_GET['identifier']
        ]);
        if (!$lookupCheck->fetchColumn()) {
            http_response_code(404);
        }
    }
}

// Resolve student ownership before the shared page header sends response headers.
if ($page === 'repair_detail' && $user['role'] === 'student') {
    $accessCheck = campus_db()->prepare(
        'SELECT 1 FROM repair_tickets WHERE id = ? AND student_id = ?'
    );
    $accessCheck->execute([(int) ($_GET['id'] ?? 0), (int) $user['id']]);
    if (!$accessCheck->fetchColumn()) {
        http_response_code(404);
    }
}

ob_start('campus_scope_links');
campus_header('校园综合服务', $user);
switch ($page) {
    case 'home':
        campus_home($user);
        break;
    case 'account':
        campus_account_page($user);
        break;
    case 'courses':
        campus_require_role(['student']);
        campus_courses_page($user);
        break;
    case 'course':
        campus_require_active();
        campus_course_page($user);
        break;
    case 'exams':
        campus_require_role(['student']);
        campus_exams_page($user);
        break;
    case 'grades':
        campus_grades_page($user);
        break;
    case 'card':
        campus_require_role(['student']);
        campus_card_page($user);
        break;
    case 'repairs':
        campus_require_role(['student', 'repair_staff', 'admin']);
        campus_repairs_page($user);
        break;
    case 'repair_detail':
        campus_require_role(['student', 'repair_staff', 'admin']);
        campus_repair_detail_page($user);
        break;
    case 'teacher':
        campus_require_role(['teacher']);
        campus_teacher_page($user);
        break;
    case 'support_lookup':
        campus_support_lookup_page($user);
        break;
    case 'admin':
        campus_admin_page($user);
        break;
    default:
        http_response_code(404);
        echo '<section class="card"><h1>页面不存在</h1><p>请从校园服务首页进入。</p></section>';
}
campus_footer();
