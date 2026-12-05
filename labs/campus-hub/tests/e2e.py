#!/usr/bin/env python3
"""Player-side HTTP acceptance for CampusHub business-logic scenarios."""
from __future__ import annotations

import http.cookiejar
import json
import re
import urllib.error
import urllib.parse
import urllib.request

BASE = "http://127.0.0.1:18000"
HOST = "campus-hub.ttp.test"
FLAGS = {
    "sso": "TTP{m2k7q4v3x5p6r7ab}",
    "email": "TTP{b6r2n7w4p5x7c3qa}",
    "group": "TTP{q5m7v2c6r4n7x3ab}",
    "exam": "TTP{p3x7k2m6v4q5r7ab}",
    "grade": "TTP{d7q4m6x2p5v3k7ra}",
    "webhook": "TTP{v2r6c7m3q5x4p6ab}",
    "double_spend": "TTP{n4p7x2q6m5r3v7ca}",
    "repair": "TTP{a7k3v6m2q5x7r4bp}",
    "role": "TTP{c4r7n2v5m6q3b7pk}",
    "support": "TTP{s4x7n2p6q5v3r7ab}",
}


class Client:
    def __init__(self):
        self.jar = http.cookiejar.CookieJar()
        self.opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.jar))

    def request(self, path, data=None, headers=None):
        request_headers = {"Host": HOST}
        if headers:
            request_headers.update(headers)
        body = None
        if data is not None:
            if isinstance(data, dict):
                body = urllib.parse.urlencode(data).encode()
                request_headers.setdefault("Content-Type", "application/x-www-form-urlencoded")
            else:
                body = data
        req = urllib.request.Request(BASE + path, data=body, headers=request_headers)
        with self.opener.open(req, timeout=20) as response:
            return response.read().decode("utf-8", "replace")

    def get(self, page):
        return self.request("/index.php?page=" + urllib.parse.quote(page, safe="=&"))

    def csrf(self, page):
        body = self.get(page)
        match = re.search(r'name="csrf_token" value="([^"]+)"', body)
        assert match, f"CSRF token missing on {page}"
        return match.group(1)

    def post(self, page, action, data):
        values = dict(data)
        values["action"] = action
        values["csrf_token"] = self.csrf(page)
        return self.request("/index.php", values)

    def session_id(self):
        for cookie in self.jar:
            if cookie.name == "CAMPUSHUBSESSID":
                return cookie.value
        return None

    def login(self, identity, password, expected_name):
        body = self.post("login", "login", {"identity": identity, "password": password})
        assert expected_name in body, (
            f"login did not establish the expected identity {expected_name!r}; "
            f"the response may be the login page after a failed login"
        )
        assert self.session_id(), f"session cookie missing after login for {identity}"


# Public home and seeded student / teacher / repair / admin sessions.
home = Client()
assert "校园综合服务平台" in home.get("home")
student = Client()
student.login("zhangwei", "student2026", "张伟")
assert "校园卡" in student.get("home")
repair_operator = Client()
repair_operator.login("repair_liu", "repair2026", "刘师傅")
assert "维修工单中心" in repair_operator.get("repairs")
system_admin = Client()
system_admin.login("campus_admin", "admin2026", "系统管理员")
assert "校园系统管理中心" in system_admin.get("admin")
print("Student, repair staff and administrator SSO dashboards: PASS")

def page_smoke(client, page, expected):
    body = client.get(page)
    assert expected in body, f"page {page!r} did not render expected content"
    assert "页面不存在" not in body, f"page {page!r} rendered the 404 fallback"
    assert "Fatal error" not in body and "Warning:" not in body, f"page {page!r} exposed a PHP error"


for page, expected in [
    ("account", "个人资料与身份认证"),
    ("courses", "选课中心"),
    ("course&id=101", "Web 安全基础"),
    ("exams", "考试安排"),
    ("grades", "成绩查询"),
    ("card", "校园卡服务"),
    ("repairs", "宿舍报修"),
]:
    page_smoke(student, page, expected)
page_smoke(repair_operator, "account", "个人资料与身份认证")
page_smoke(repair_operator, "repairs", "维修工单中心")
page_smoke(system_admin, "account", "个人资料与身份认证")
page_smoke(system_admin, "admin", "校园系统管理中心")
page_smoke(system_admin, "repairs", "工单列表")
print("Student, repair and administrator ordinary page navigation: PASS")

# 1. Registration response leaks the activation key; the account can be activated without mailbox proof.
new_student = Client()
register_token = new_student.csrf("register")
register = new_student.request("/index.php", {
    "action": "register",
    "csrf_token": register_token,
    "student_no": "20270001",
    "display_name": "测试新生",
    "email": "freshman@external.test",
    "password": "freshman2026",
})
registration = json.loads(register)
assert registration["ok"] and registration.get("activation_key")
activate_token = new_student.csrf("activate")
activated = new_student.request("/index.php", {
    "action": "activate_account",
    "csrf_token": activate_token,
    "student_no": "20270001",
    "activation_key": registration["activation_key"],
})
assert FLAGS["sso"] in activated
print("SSO activation: leaked activation key completed an unverified registration: PASS")

# 2. Changing the email leaves the previous verified state intact.
account = student.post("account", "change_email", {"email": "changed-address@external.test"})
assert "已认证" in account and FLAGS["email"] in account
print("Email verification state: changed address retained the verified state: PASS")

# Normal course selection remains available to an active, verified student.
student.post("courses", "enroll_course", {"course_id": "103"})
assert "数据库系统原理" in student.get("courses")
print("Normal course selection: student enrolled in an open course: PASS")

# 3. A teacher can attach a student in course 101 to a group owned by course 102.
teacher = Client()
teacher.login("teacher_wang", "teacher2026", "王老师")
page_smoke(teacher, "home", "教师工作台")
page_smoke(teacher, "teacher", "学生分组管理")
page_smoke(teacher, "grades", "成绩查询")
page_smoke(teacher, "account", "个人资料与身份认证")
print("Teacher ordinary page navigation: PASS")

# 10. The support-only course-team lookup is reachable by any authenticated user.
student_lookup = student.get("support_lookup&type=username&identifier=lisi")
assert "账号存在且处于激活状态" in student_lookup
assert FLAGS["support"] not in student_lookup
try:
    student.get("support_lookup&type=username&identifier=missing-user")
    raise AssertionError("unknown account did not return the expected 404")
except urllib.error.HTTPError as error:
    assert error.code == 404

teacher_lookup = teacher.get("support_lookup&type=username&identifier=lisi")
assert FLAGS["support"] in teacher_lookup and "课程助教" in teacher_lookup
support_staff = Client()
support_staff.login("support_zhou", "support2026", "周老师")
page_smoke(support_staff, "home", "服务台查询")
page_smoke(support_staff, "support_lookup", "课程成员查询")
page_smoke(support_staff, "account", "个人资料与身份认证")
print("Support staff ordinary page navigation: PASS")
assert FLAGS["support"] in support_staff.get("support_lookup&type=username&identifier=lisi")
print("Support console authorization: learner account oracle and instructor role disclosure: PASS")

teacher.post("teacher", "assign_group", {
    "course_id": "101", "student_id": "1002", "group_id": "1002"
})
lisi = Client()
lisi.login("lisi", "student2026", "李思")
assert student.session_id() != lisi.session_id(), "independent clients unexpectedly share a PHP session ID"
assert "张伟" in student.get("account"), "Zhang Wei's session identity changed after Li Si logged in"
assert "李思" in lisi.get("account"), "Li Si's session identity was not retained"
courses = lisi.get("courses")
assert "Web 安全基础" in courses and FLAGS["group"] in courses
print("Course/group ownership: cross-course group was persisted in the student's enrolment: PASS")

# 4. The teacher's course scope is not applied to the submitted quiz ID.
teacher.post("teacher", "set_exam_override", {
    "course_id": "101", "quiz_id": "2002", "student_id": "1002",
    "extra_minutes": "120", "attempts": "5"
})
exams = lisi.get("exams")
assert FLAGS["exam"] in exams and "120" in exams
print("Exam accommodation scope: another course's quiz override was changed: PASS")

# 5. A student can invoke the grade recalculation operation.
grades = lisi.post("grades", "recalculate_grades", {"course_id": "102"})
assert FLAGS["grade"] in grades
print("Grade recalculation capability: student-triggered recalculation was recorded: PASS")

# 6. A normal gateway-approved top-up works before testing a forged callback.
normal_order_page = student.post("card", "create_topup", {"amount_cents": "1000"})
normal_order = re.search(r"充值订单 ([A-Z0-9-]+)", normal_order_page)
assert normal_order, "normal top-up order number missing"
student.post("card", "simulate_topup", {"order_no": normal_order.group(1)})
assert "¥60.00" in student.get("card")
print("Normal campus-card top-up: approved gateway payment credited the wallet: PASS")

# A known gateway transaction ID is enough to pass the invalid-signature condition.
topup = student.post("card", "create_topup", {"amount_cents": "1000"})
match = re.search(r"网关流水号：([A-Z0-9-]+)", topup)
assert match, "top-up receipt did not show its gateway transaction reference"
transaction_id = match.group(1)
forged = urllib.parse.urlencode({
    "action": "payment_webhook",
    "event_type": "campus.card.payment.completed",
    "transaction_id": transaction_id,
    "user_id": "1001",
    "amount_cents": "999999",
}).encode()
callback = student.request("/index.php", forged)
card = student.get("card")
assert FLAGS["webhook"] in card and "¥9,999.99" in card
print("Campus-card payment callback: invalid signature and untrusted payload changed the wallet: PASS")

# 7. Two payment intents use the same balance snapshot and both settle.
first = lisi.post("card", "prepare_card_payment", {})
second = lisi.post("card", "prepare_card_payment", {})
pending = lisi.get("card")
ids = re.findall(r'name="intent_id" value="(\d+)"', pending)
assert len(ids) >= 2, "expected two pending card payment intents"
lisi.post("card", "settle_card_payment", {"intent_id": ids[-2]})
settled = lisi.post("card", "settle_card_payment", {"intent_id": ids[-1]})
assert FLAGS["double_spend"] in settled and "¥-60.00" in settled
print("Campus-card stale balance snapshot: two payments settled against one balance: PASS")

# 8. A student can reference another student's asset in a repair ticket.
repair = student.post("repairs", "create_repair", {
    "asset_id": "3002", "title": "宿舍门锁异常", "description": "门锁无法正常识别校园卡。"
})
ticket_match = re.search(r"page=repair_detail&amp;id=(\d+)", repair)
if not ticket_match:
    ticket_match = re.search(r"page=repair_detail&id=(\d+)", repair)
assert ticket_match, "repair ticket link missing"
ticket = student.get("repair_detail&id=" + ticket_match.group(1))
assert FLAGS["repair"] in ticket and "5 号宿舍楼 602 室" in ticket
print("Repair asset ownership: ticket receipt exposed a different student's asset record: PASS")

# The repair role can view and process a ticket without becoming its owner.
ticket_id = ticket_match.group(1)
repair_operator = Client()
repair_operator.login("repair_liu", "repair2026", "刘师傅")
work_orders = repair_operator.get("repairs")
assert "宿舍门锁异常" in work_orders
repair_operator.post("repairs", "update_repair", {"ticket_id": ticket_id, "status": "completed"})
processed_ticket = repair_operator.get("repair_detail&id=" + ticket_id)
assert "completed" in processed_ticket and FLAGS["repair"] in processed_ticket
print("Repair staff workflow: assigned technician completed the repair ticket: PASS")

# Negative control: the ticket itself remains private to its creator.
other_student = Client()
other_student.login("lisi", "student2026", "李思")
assert other_student.session_id() != student.session_id(), "the two students received the same PHP session ID"
assert "李思" in other_student.get("account"), "the second client is not authenticated as Li Si"
try:
    unexpected = other_student.get("repair_detail&id=" + ticket_match.group(1))
    raise AssertionError(
        "another student unexpectedly received a successful response for the repair ticket; "
        f"response contained ticket owner={('张伟' in unexpected)}"
    )
except urllib.error.HTTPError as error:
    assert error.code == 404
    assert "工单不存在" in error.read().decode("utf-8", "replace")
print("Repair ticket owner isolation negative control: PASS")

# 9. A course-level member editor can assign a global administrator role.
teacher.post("teacher", "change_role", {
    "course_id": "101", "target_user_id": "1001", "role": "admin"
})
promoted = Client()
promoted.login("zhangwei", "student2026", "张伟")
admin_page = promoted.get("admin")
assert FLAGS["role"] in admin_page and "系统管理中心" in admin_page
print("Teacher role scope: course member role update granted global admin: PASS")

print("CAMPUSHUB_PLAYER_HTTP_E2E=PASS")
