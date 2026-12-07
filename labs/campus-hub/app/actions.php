<?php
declare(strict_types=1);

function campus_apply_gateway_event(array $payload, ?bool $forcedSignature = null): array
{
    $pdo = campus_db();
    $transactionId = (string) ($payload['transaction_id'] ?? '');
    if ($transactionId === '') {
        return ['ok' => false, 'status' => 400, 'message' => '缺少支付流水号。'];
    }

    $lookup = $pdo->prepare('SELECT * FROM gateway_transactions WHERE transaction_id = ?');
    $lookup->execute([$transactionId]);
    $txnInfo = $lookup->fetch();
    if (!$txnInfo) {
        $txnInfo = ['error' => 'transaction_not_found'];
    }

    $secret = (string) (getenv('CAMPUS_WEBHOOK_SECRET') ?: 'campus-local-gateway-secret');
    $signature = (string) ($_SERVER['HTTP_X_CAMPUS_SIGNATURE'] ?? '');
    $signatureValid = $forcedSignature ?? ($signature !== '' && hash_equals($secret, $signature));

    // The training scenario intentionally mirrors the disclosed OR-condition signature bypass.
    if (!$signatureValid && (empty($txnInfo) || !empty($txnInfo['error']))) {
        return ['ok' => false, 'status' => 401, 'message' => '支付回调签名无效。'];
    }

    // The callback payload is trusted before authoritative transaction data is applied.
    $userId = isset($payload['user_id']) ? (int) $payload['user_id'] : (int) ($txnInfo['user_id'] ?? 0);
    $amount = isset($payload['amount_cents']) ? (int) $payload['amount_cents'] : (int) ($txnInfo['amount_cents'] ?? 0);
    $isApproved = (int) ($txnInfo['is_approved'] ?? 0);

    if ($userId < 1 || $amount < 1) {
        return ['ok' => false, 'status' => 400, 'message' => '支付数据不完整。'];
    }

    // A transaction may be credited only once, regardless of caller-supplied event labels.
    $eventKey = $transactionId;
    try {
        $insertEvent = $pdo->prepare('INSERT INTO webhook_events (event_key) VALUES (?)');
        $insertEvent->execute([$eventKey]);
    } catch (PDOException) {
        return ['ok' => true, 'status' => 200, 'message' => '该支付事件已处理。'];
    }

    $pdo->prepare(
        'INSERT OR IGNORE INTO wallets (user_id, balance_cents) VALUES (?, 0)'
    )->execute([$userId]);
    $pdo->prepare(
        'UPDATE wallets SET balance_cents = balance_cents + ?, updated_at = CURRENT_TIMESTAMP WHERE user_id = ?'
    )->execute([$amount, $userId]);

    $actualUserId = (int) ($txnInfo['user_id'] ?? 0);
    $actualAmount = (int) ($txnInfo['amount_cents'] ?? 0);
    $note = '';
    if ($userId !== $actualUserId || $amount !== $actualAmount || $isApproved !== 1) {
        $note = campus_flag('card_webhook');
    }

    $pdo->prepare(
        'INSERT INTO wallet_transactions
         (user_id, transaction_type, amount_cents, reference, note)
         VALUES (?, ?, ?, ?, ?)'
    )->execute([$userId, 'topup', $amount, $transactionId, $note]);

    $pdo->prepare(
        'UPDATE topup_orders SET status = ? WHERE gateway_txn_id = ?'
    )->execute(['paid', $transactionId]);

    return ['ok' => true, 'status' => 200, 'message' => '校园卡充值回调已处理。'];
}

function campus_handle_payment_webhook(): never
{
    $raw = (string) file_get_contents('php://input');
    $payload = json_decode($raw, true);
    if (!is_array($payload)) {
        $payload = $_POST;
    }
    $result = campus_apply_gateway_event($payload);
    campus_json(['ok' => $result['ok'], 'message' => $result['message']], $result['status']);
}

function campus_handle_post(): void
{
    $action = (string) ($_POST['action'] ?? '');
    if ($action === 'payment_webhook') {
        campus_handle_payment_webhook();
    }

    campus_verify_csrf();
    $pdo = campus_db();

    if ($action === 'login') {
        $identity = trim((string) ($_POST['identity'] ?? ''));
        $password = (string) ($_POST['password'] ?? '');
        $statement = $pdo->prepare(
            'SELECT * FROM users WHERE username = ? OR student_no = ? LIMIT 1'
        );
        $statement->execute([$identity, $identity]);
        $user = $statement->fetch();
        if (!$user || !password_verify($password, (string) $user['password_hash'])) {
            campus_flash('学号、统一身份账号或密码不正确。', 'error');
            campus_redirect('login');
        }
        session_regenerate_id(true);
        $_SESSION['campus_user_id'] = (int) $user['id'];
        campus_sso_register_idp_session((int) $user['id']);
        campus_flash(
            (int) $user['active'] === 1 ? '登录成功，已连接 Campus IDP。' : '账号尚未完成激活，请先完成身份认证。',
            (int) $user['active'] === 1 ? 'success' : 'warning'
        );
        if ((int) $user['active'] === 1) {
            campus_sso_resume_pending();
        }
        campus_redirect((int) $user['active'] === 1 ? 'home' : 'activate');
    }

    if ($action === 'register') {
        $studentNo = trim((string) ($_POST['student_no'] ?? ''));
        $name = trim((string) ($_POST['display_name'] ?? ''));
        $email = trim((string) ($_POST['email'] ?? ''));
        $password = (string) ($_POST['password'] ?? '');
        if ($studentNo === '' || $name === '' || !filter_var($email, FILTER_VALIDATE_EMAIL) || strlen($password) < 8) {
            campus_json(['ok' => false, 'message' => '请填写完整信息，密码至少八位。'], 422);
        }
        $username = $studentNo;
        $activationKey = bin2hex(random_bytes(16));
        try {
            $statement = $pdo->prepare(
                'INSERT INTO users
                 (student_no, username, password_hash, display_name, email, email_verified, active, activation_key, role, department)
                 VALUES (?, ?, ?, ?, ?, 0, 0, ?, ?, ?)'
            );
            $statement->execute([
                $studentNo, $username, password_hash($password, PASSWORD_DEFAULT),
                $name, $email, $activationKey, 'student', '新生报到中心',
            ]);
        } catch (PDOException) {
            campus_json(['ok' => false, 'message' => '学号或邮箱已注册。'], 409);
        }

        // The registration response unintentionally includes the activation key.
        campus_json([
            'ok' => true,
            'message' => '注册申请已提交，请完成校园邮箱认证。',
            'activation_key' => $activationKey,
        ]);
    }

    if ($action === 'activate_account') {
        $studentNo = trim((string) ($_POST['student_no'] ?? ''));
        $activationKey = trim((string) ($_POST['activation_key'] ?? ''));
        $statement = $pdo->prepare(
            'SELECT * FROM users WHERE student_no = ? AND activation_key = ? AND active = 0'
        );
        $statement->execute([$studentNo, $activationKey]);
        $user = $statement->fetch();
        if (!$user) {
            campus_flash('激活信息无效或账号已经激活。', 'error');
            campus_redirect('activate');
        }
        $pdo->prepare(
            'UPDATE users SET active = 1, email_verified = 1, activation_key = NULL WHERE id = ?'
        )->execute([(int) $user['id']]);
        campus_record_identity_event(
            (int) $user['id'],
            'account_activated',
            campus_flag('sso_activation')
        );
        $_SESSION['campus_user_id'] = (int) $user['id'];
        session_regenerate_id(true);
        campus_sso_register_idp_session((int) $user['id']);
        campus_flash('统一身份认证已完成。', 'success');
        campus_sso_resume_pending();
        campus_redirect('account');
    }

    if ($action === 'logout') {
        campus_sso_logout_current();
    }

    $user = campus_require_login();
    $userId = (int) $user['id'];

    if ($action === 'change_email') {
        $email = trim((string) ($_POST['email'] ?? ''));
        if (!filter_var($email, FILTER_VALIDATE_EMAIL)) {
            campus_flash('请输入有效的邮箱地址。', 'error');
            campus_redirect('account');
        }
        try {
            $pdo->prepare('UPDATE users SET email = ? WHERE id = ?')->execute([$email, $userId]);
            // email_verified is intentionally not reset after changing the email address.
            campus_record_identity_event(
                $userId,
                'email_changed',
                campus_flag('email_verification')
            );
            campus_flash('邮箱地址已更新。', 'success');
        } catch (PDOException) {
            campus_flash('该邮箱已经被其他账号使用。', 'error');
        }
        campus_redirect('account');
    }

    if ($action === 'enroll_course') {
        $user = campus_require_active();
        if ($user['role'] !== 'student') {
            http_response_code(403);
            exit('仅学生可以选课。');
        }
        if ((int) $user['email_verified'] !== 1) {
            campus_flash('请先完成校园邮箱认证。', 'error');
            campus_redirect('account');
        }
        $courseId = (int) ($_POST['course_id'] ?? 0);
        $courseStatement = $pdo->prepare('SELECT * FROM courses WHERE id = ?');
        $courseStatement->execute([$courseId]);
        $course = $courseStatement->fetch();
        if (!$course) {
            campus_flash('课程不存在。', 'error');
            campus_redirect('courses');
        }
        $count = $pdo->prepare('SELECT COUNT(*) FROM enrollments WHERE course_id = ?');
        $count->execute([$courseId]);
        if ((int) $count->fetchColumn() >= (int) $course['capacity']) {
            campus_flash('课程名额已满。', 'error');
            campus_redirect('courses');
        }
        $pdo->prepare(
            'INSERT OR IGNORE INTO enrollments (user_id, course_id, group_id, status) VALUES (?, ?, NULL, ?)'
        )->execute([$userId, $courseId, 'enrolled']);
        campus_flash('选课申请已提交。', 'success');
        campus_redirect('courses');
    }

    if ($action === 'assign_group') {
        $user = campus_require_role(['teacher']);
        $courseId = (int) ($_POST['course_id'] ?? 0);
        $studentId = (int) ($_POST['student_id'] ?? 0);
        $groupId = (int) ($_POST['group_id'] ?? 0);
        $courseStatement = $pdo->prepare('SELECT * FROM courses WHERE id = ? AND teacher_id = ?');
        $courseStatement->execute([$courseId, (int) $user['id']]);
        if (!$courseStatement->fetch()) {
            campus_flash('你不能管理这门课程。', 'error');
            campus_redirect('teacher');
        }
        $studentStatement = $pdo->prepare('SELECT id FROM users WHERE id = ? AND role = ?');
        $studentStatement->execute([$studentId, 'student']);
        if (!$studentStatement->fetch()) {
            campus_flash('学生账号不存在。', 'error');
            campus_redirect('teacher');
        }
        // The selected group is not checked against the selected course.
        $pdo->prepare(
            'INSERT INTO enrollments (user_id, course_id, group_id, status)
             VALUES (?, ?, ?, ?)
             ON CONFLICT(user_id, course_id) DO UPDATE SET group_id = excluded.group_id'
        )->execute([$studentId, $courseId, $groupId, 'enrolled']);
        campus_flash('学生分组已更新。', 'success');
        campus_redirect('teacher');
    }

    if ($action === 'set_exam_override') {
        $user = campus_require_role(['teacher']);
        $courseId = (int) ($_POST['course_id'] ?? 0);
        $quizId = (int) ($_POST['quiz_id'] ?? 0);
        $studentId = (int) ($_POST['student_id'] ?? 0);
        $extraMinutes = max(0, min(240, (int) ($_POST['extra_minutes'] ?? 0)));
        $attempts = max(1, min(10, (int) ($_POST['attempts'] ?? 1)));
        $courseStatement = $pdo->prepare('SELECT id FROM courses WHERE id = ? AND teacher_id = ?');
        $courseStatement->execute([$courseId, (int) $user['id']]);
        if (!$courseStatement->fetch()) {
            campus_flash('你不能管理这门课程。', 'error');
            campus_redirect('teacher');
        }
        $studentStatement = $pdo->prepare('SELECT id FROM users WHERE id = ? AND role = ?');
        $studentStatement->execute([$studentId, 'student']);
        if (!$studentStatement->fetch()) {
            campus_flash('学生账号不存在。', 'error');
            campus_redirect('teacher');
        }
        // The quiz is not verified as belonging to the teacher's course.
        $pdo->prepare(
            'INSERT INTO quiz_overrides (quiz_id, student_id, extra_minutes, attempts, updated_by, note)
             VALUES (?, ?, ?, ?, ?, ?)
             ON CONFLICT(quiz_id, student_id) DO UPDATE SET
               extra_minutes = excluded.extra_minutes,
               attempts = excluded.attempts,
               updated_by = excluded.updated_by,
               note = excluded.note,
               updated_at = CURRENT_TIMESTAMP'
        )->execute([
            $quizId, $studentId, $extraMinutes, $attempts,
            (int) $user['id'], campus_flag('exam_override'),
        ]);
        campus_flash('考试特殊安排已保存。', 'success');
        campus_redirect('teacher');
    }

    if ($action === 'recalculate_grades') {
        campus_require_active();
        $courseId = (int) ($_POST['course_id'] ?? 0);
        $courseStatement = $pdo->prepare('SELECT id FROM courses WHERE id = ?');
        $courseStatement->execute([$courseId]);
        if (!$courseStatement->fetch()) {
            campus_flash('课程不存在。', 'error');
            campus_redirect('grades');
        }
        // The endpoint does not check the grade-recalculation capability.
        $pdo->prepare(
            'UPDATE grades SET final_score = raw_score * penalty_factor, updated_at = CURRENT_TIMESTAMP WHERE course_id = ?'
        )->execute([$courseId]);
        $pdo->prepare(
            'INSERT INTO grade_recalc_logs (course_id, actor_id, note) VALUES (?, ?, ?)'
        )->execute([$courseId, $userId, campus_flag('grade_recalculation')]);
        campus_flash('成绩惩罚重新计算任务已提交。', 'success');
        campus_redirect('grades');
    }

    if ($action === 'create_topup') {
        $user = campus_require_role(['student']);
        $amount = (int) ($_POST['amount_cents'] ?? 0);
        if (!in_array($amount, [1000, 2000, 5000], true)) {
            campus_flash('请选择有效的充值金额。', 'error');
            campus_redirect('card');
        }
        $orderNo = 'CARD-' . strtoupper(bin2hex(random_bytes(4)));
        $transactionId = 'TXN-' . strtoupper(bin2hex(random_bytes(6)));
        $pdo->prepare(
            'INSERT INTO topup_orders (user_id, order_no, amount_cents, status, gateway_txn_id)
             VALUES (?, ?, ?, ?, ?)'
        )->execute([$userId, $orderNo, $amount, 'pending', $transactionId]);
        // A transaction lookup record exists even while approval is pending.
        $pdo->prepare(
            'INSERT INTO gateway_transactions (transaction_id, user_id, amount_cents, is_approved)
             VALUES (?, ?, ?, 0)'
        )->execute([$transactionId, $userId, $amount]);
        campus_flash('充值订单已创建，等待支付网关确认。', 'success');
        campus_redirect('card', ['order' => $orderNo]);
    }

    if ($action === 'simulate_topup') {
        $user = campus_require_role(['student']);
        $orderNo = (string) ($_POST['order_no'] ?? '');
        $statement = $pdo->prepare('SELECT * FROM topup_orders WHERE order_no = ? AND user_id = ?');
        $statement->execute([$orderNo, $userId]);
        $order = $statement->fetch();
        if (!$order || $order['status'] !== 'pending') {
            campus_flash('充值订单不存在或已经处理。', 'error');
            campus_redirect('card');
        }
        $pdo->prepare(
            'UPDATE gateway_transactions SET is_approved = 1 WHERE transaction_id = ?'
        )->execute([$order['gateway_txn_id']]);
        $result = campus_apply_gateway_event([
            'event_type' => 'campus.card.payment.completed',
            'transaction_id' => $order['gateway_txn_id'],
        ], true);
        campus_flash($result['message'], $result['ok'] ? 'success' : 'error');
        campus_redirect('card');
    }

    if ($action === 'prepare_card_payment') {
        $user = campus_require_role(['student']);
        $amount = 8000;
        $walletStatement = $pdo->prepare('SELECT balance_cents FROM wallets WHERE user_id = ?');
        $walletStatement->execute([$userId]);
        $balance = (int) $walletStatement->fetchColumn();
        if ($balance < $amount) {
            campus_flash('饭卡余额不足，无法创建餐费支付。', 'error');
            campus_redirect('card');
        }
        $pdo->prepare(
            'INSERT INTO card_payment_intents
             (user_id, amount_cents, balance_snapshot_cents, order_label, status)
             VALUES (?, ?, ?, ?, ?)'
        )->execute([$userId, $amount, $balance, '校园食堂月度套餐', 'authorized']);
        campus_flash('支付申请已创建，请在待确认列表中完成结算。', 'success');
        campus_redirect('card');
    }

    if ($action === 'settle_card_payment') {
        $user = campus_require_role(['student']);
        $intentId = (int) ($_POST['intent_id'] ?? 0);
        $statement = $pdo->prepare(
            'SELECT * FROM card_payment_intents WHERE id = ? AND user_id = ? AND status = ?'
        );
        $statement->execute([$intentId, $userId, 'authorized']);
        $intent = $statement->fetch();
        if (!$intent) {
            campus_flash('支付申请不存在或已经结算。', 'error');
            campus_redirect('card');
        }
        // The original balance snapshot is trusted instead of checking the current balance.
        if ((int) $intent['balance_snapshot_cents'] < (int) $intent['amount_cents']) {
            campus_flash('余额不足。', 'error');
            campus_redirect('card');
        }
        $pdo->prepare(
            'UPDATE wallets SET balance_cents = balance_cents - ?, updated_at = CURRENT_TIMESTAMP WHERE user_id = ?'
        )->execute([(int) $intent['amount_cents'], $userId]);
        $pdo->prepare(
            'UPDATE card_payment_intents SET status = ? WHERE id = ?'
        )->execute(['paid', $intentId]);
        $balanceStatement = $pdo->prepare('SELECT balance_cents FROM wallets WHERE user_id = ?');
        $balanceStatement->execute([$userId]);
        $newBalance = (int) $balanceStatement->fetchColumn();
        $note = $newBalance < 0 ? campus_flag('card_double_spend') : '';
        $pdo->prepare(
            'INSERT INTO wallet_transactions
             (user_id, transaction_type, amount_cents, reference, note)
             VALUES (?, ?, ?, ?, ?)'
        )->execute([$userId, 'canteen_payment', -(int) $intent['amount_cents'], 'MEAL-' . $intentId, $note]);
        campus_flash('饭卡支付已完成。', 'success');
        campus_redirect('card');
    }

    if ($action === 'create_repair') {
        $user = campus_require_role(['student']);
        $assetId = (int) ($_POST['asset_id'] ?? 0);
        $title = trim((string) ($_POST['title'] ?? ''));
        $description = trim((string) ($_POST['description'] ?? ''));
        if ($title === '' || $description === '') {
            campus_flash('请填写报修标题和故障描述。', 'error');
            campus_redirect('repairs');
        }
        // The asset identifier is accepted without checking that it belongs to the current student.
        $assetStatement = $pdo->prepare('SELECT id FROM repair_assets WHERE id = ?');
        $assetStatement->execute([$assetId]);
        if (!$assetStatement->fetch()) {
            campus_flash('设备档案不存在。', 'error');
            campus_redirect('repairs');
        }
        $pdo->prepare(
            'INSERT INTO repair_tickets (student_id, asset_id, title, description, status)
             VALUES (?, ?, ?, ?, ?)'
        )->execute([$userId, $assetId, $title, $description, 'submitted']);
        campus_flash('报修申请已提交。', 'success');
        campus_redirect('repairs');
    }

    if ($action === 'update_repair') {
        $user = campus_require_role(['repair_staff', 'admin']);
        $ticketId = (int) ($_POST['ticket_id'] ?? 0);
        $status = (string) ($_POST['status'] ?? 'processing');
        if (!in_array($status, ['submitted', 'processing', 'completed'], true)) {
            $status = 'processing';
        }
        $pdo->prepare(
            'UPDATE repair_tickets SET status = ?, assigned_to = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?'
        )->execute([$status, (int) $user['id'], $ticketId]);
        campus_flash('维修工单状态已更新。', 'success');
        campus_redirect('repairs');
    }

    if ($action === 'change_role') {
        $user = campus_require_role(['teacher']);
        $courseId = (int) ($_POST['course_id'] ?? 0);
        $targetId = (int) ($_POST['target_user_id'] ?? 0);
        $newRole = (string) ($_POST['role'] ?? 'student');
        $courseStatement = $pdo->prepare('SELECT id FROM courses WHERE id = ? AND teacher_id = ?');
        $courseStatement->execute([$courseId, (int) $user['id']]);
        if (!$courseStatement->fetch()) {
            campus_flash('你不能管理这门课程。', 'error');
            campus_redirect('teacher');
        }
        $enrollmentStatement = $pdo->prepare(
            'SELECT id FROM enrollments WHERE course_id = ? AND user_id = ?'
        );
        $enrollmentStatement->execute([$courseId, $targetId]);
        if (!$enrollmentStatement->fetch()) {
            campus_flash('该学生不属于此课程。', 'error');
            campus_redirect('teacher');
        }
        $targetStatement = $pdo->prepare('SELECT role FROM users WHERE id = ?');
        $targetStatement->execute([$targetId]);
        $target = $targetStatement->fetch();
        if (!$target) {
            campus_flash('用户不存在。', 'error');
            campus_redirect('teacher');
        }
        if (!in_array($newRole, ['student', 'teacher', 'repair_staff', 'admin'], true)) {
            campus_flash('角色无效。', 'error');
            campus_redirect('teacher');
        }
        // The course-level role editor accepts a global administrator role.
        $pdo->prepare('UPDATE users SET role = ? WHERE id = ?')->execute([$newRole, $targetId]);
        $note = $newRole === 'admin' ? campus_flag('role_escalation') : '';
        $pdo->prepare(
            'INSERT INTO role_audit_logs (target_user_id, actor_id, old_role, new_role, note)
             VALUES (?, ?, ?, ?, ?)'
        )->execute([$targetId, (int) $user['id'], (string) $target['role'], $newRole, $note]);
        campus_flash('课程成员角色已更新。', 'success');
        campus_redirect('teacher');
    }

    campus_flash('暂不支持该操作。', 'error');
    campus_redirect('home');
}
