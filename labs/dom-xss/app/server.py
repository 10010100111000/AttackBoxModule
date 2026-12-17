#!/usr/bin/env python3
"""栖云帮助中心 — intentionally vulnerable DOM XSS training application.

自主训练场景：真实业务（知识库 / 工单 / 内容审阅）+ 真实 DOM source->sink
机制（location.hash、postMessage、localStorage -> innerHTML）。
不冒称任何第三方产品 CVE 或 HTB/OffSec 原题复刻。

Only the Python standard library is used (http.server + sqlite3) so the
image needs no application dependencies beyond Chromium for the review bot.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import re
import secrets
import sqlite3
import time
from http import cookies
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit

APP_DIR = Path(__file__).resolve().parent
STATIC_DIR = APP_DIR / "static"
DATA_DIR = Path(os.environ.get("DOM_XSS_DATA_DIR", "/var/lib/dom-xss"))
DB_PATH = Path(os.environ.get("DOM_XSS_DB", str(DATA_DIR / "app.db")))
FLAG_FILE = Path(os.environ.get("DOM_XSS_FLAG_FILE", "/opt/dom-xss/private/flag.txt"))
QUEUE_DIR = Path(os.environ.get("DOM_XSS_QUEUE_DIR", "/run/dom-xss/queue"))
SHARED_DIR = Path(os.environ.get("DOM_XSS_SHARED_DIR", "/run/dom-xss/shared"))
ADMIN_PASSWORD_FILE = SHARED_DIR / "admin-password"
PORT = int(os.environ.get("PORT", "8080"))
FLAG_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")
SESSION_TTL = 12 * 3600

PAGES = {
    "/": "index.html",
    "/articles": "articles.html",
    "/article": "article.html",
    "/search": "search.html",
    "/login": "login.html",
    "/register": "register.html",
    "/tickets": "tickets.html",
    "/ticket": "ticket.html",
    "/review": "review.html",
    "/share-card": "share-card.html",
    "/admin": "admin.html",
    "/account": "account.html",
    "/about": "about.html",
    "/status": "status.html",
    "/embed/card.html": "embed/card.html",
}


def now() -> int:
    return int(time.time())


def hash_password(password: str, salt: str | None = None) -> str:
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 120_000)
    return f"pbkdf2${salt}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        _, salt, _ = stored.split("$", 2)
    except ValueError:
        return False
    return hmac.compare_digest(hash_password(password, salt), stored)


def db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    return conn


SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    username TEXT UNIQUE NOT NULL,
    display_name TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('customer','agent','admin')),
    password_hash TEXT NOT NULL,
    created_at INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS categories (
    id INTEGER PRIMARY KEY,
    slug TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    description TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS articles (
    id INTEGER PRIMARY KEY,
    category_id INTEGER NOT NULL REFERENCES categories(id),
    author_id INTEGER NOT NULL REFERENCES users(id),
    slug TEXT UNIQUE NOT NULL,
    title TEXT NOT NULL,
    summary TEXT NOT NULL,
    body TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('published','draft')),
    visibility TEXT NOT NULL CHECK (visibility IN ('public','internal')),
    views INTEGER NOT NULL DEFAULT 0,
    created_at INTEGER NOT NULL,
    updated_at INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS tickets (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    assignee_id INTEGER REFERENCES users(id),
    subject TEXT NOT NULL,
    category TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('open','pending','resolved','closed')),
    priority TEXT NOT NULL CHECK (priority IN ('low','normal','high')),
    created_at INTEGER NOT NULL,
    updated_at INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS ticket_messages (
    id INTEGER PRIMARY KEY,
    ticket_id INTEGER NOT NULL REFERENCES tickets(id),
    author_id INTEGER NOT NULL REFERENCES users(id),
    body TEXT NOT NULL,
    internal_note INTEGER NOT NULL DEFAULT 0,
    created_at INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS review_requests (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    url TEXT NOT NULL,
    reason TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('pending','completed','rejected')),
    created_at INTEGER NOT NULL,
    reviewed_at INTEGER
);
CREATE TABLE IF NOT EXISTS internal_notes (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    body TEXT NOT NULL,
    created_by INTEGER NOT NULL REFERENCES users(id),
    created_at INTEGER NOT NULL,
    updated_at INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS sessions (
    token TEXT PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    csrf TEXT NOT NULL,
    created_at INTEGER NOT NULL,
    expires_at INTEGER NOT NULL
);
"""

CATEGORIES = [
    ("account", "账号与登录", "注册、登录、密码与账号安全相关问题。"),
    ("billing", "账单与发票", "套餐、续费、发票和退款说明。"),
    ("product", "产品使用", "栖云协作产品的日常使用指南。"),
    ("troubleshooting", "故障排查", "常见报错与自助排查步骤。"),
]

# slug, category, title, summary, body paragraphs
ARTICLES = [
    ("reset-password", "account", "如何重置登录密码",
     "忘记密码时通过注册邮箱自助重置的完整步骤。",
     "在登录页点击「忘记密码」，输入注册邮箱后，系统会发送一封有效期 30 分钟的重置邮件。\n\n如果没有收到邮件，请先检查垃圾邮件文件夹，并确认填写的是注册时使用的邮箱。重置链接只能使用一次，过期后需要重新申请。\n\n重置成功后，其他设备上的登录会话会被自动注销，需要使用新密码重新登录。"),
    ("two-factor", "account", "开启两步验证",
     "为账号绑定验证器应用，降低密码泄露带来的风险。",
     "进入「账号设置 → 安全」，选择「两步验证」并使用验证器应用扫描二维码。\n\n绑定成功后请妥善保存恢复代码。更换手机时可以使用恢复代码重新绑定；恢复代码遗失时需要联系客服核验身份后处理。"),
    ("invoice-guide", "billing", "发票开具说明",
     "电子发票的申请入口、抬头修改与下载方式。",
     "管理员可以在「账单 → 发票」中为已支付订单申请电子发票，支持增值税普通发票与专用发票。\n\n发票抬头在开具前可以修改，开具后如需更正需要先作废原发票再重新申请。电子发票通常在申请后一个工作日内发送到管理员邮箱，也可以在账单页直接下载。"),
    ("refund-policy", "billing", "退款政策",
     "订阅服务在不同阶段的退款规则。",
     "新购套餐在付款后 7 天内且未实际使用核心功能时，可以申请全额退款。续费订单原则上不支持退款，但因系统故障导致服务不可用的情况除外。\n\n退款会原路返回到付款账户，到账时间取决于支付渠道，一般为 3 到 10 个工作日。"),
    ("share-document", "product", "把文档分享给外部协作者",
     "生成分享链接、设置有效期与访问权限。",
     "在文档右上角点击「分享」，可以生成只读或可编辑的分享链接，并设置链接有效期与访问密码。\n\n分享链接的访问记录可以在「文档 → 分享管理」中查看。撤销链接后，旧链接会立即失效，已经下载到本地的副本不受影响。"),
    ("search-tips", "product", "站内搜索使用技巧",
     "用关键词、分类和分享链接快速定位帮助文章。",
     "帮助中心搜索支持中文关键词与分类筛选。搜索结果页的地址可以复制分享给同事，对方打开后会看到相同的关键词与结果。\n\n最近搜索过的关键词会保存在当前浏览器中，方便下次快速再次搜索；清除浏览器站点数据即可删除这些记录。"),
    ("embed-card", "product", "在合作站点嵌入帮助卡片",
     "用嵌入卡片把帮助文章摘要展示到自己的网站上。",
     "合作站点可以把帮助卡片嵌入自己的页面，并通过页面消息把要展示的文章标题与摘要传给卡片。\n\n卡片只负责展示标题、摘要和「查看全文」入口，点击后会跳转到帮助中心原文。嵌入前请确认卡片尺寸与页面布局匹配。"),
    ("upload-failed", "troubleshooting", "文件上传失败怎么办",
     "上传中断、格式不支持与容量上限的排查方法。",
     "单文件上传上限为 200MB，支持常见文档、图片与压缩包格式。上传中断时请检查网络连接，并尝试缩小文件或更换浏览器重试。\n\n如果提示「文件类型不被允许」，说明该扩展名在安全策略中被禁用，可以压缩后再上传，或联系管理员调整策略。"),
    ("sync-delay", "troubleshooting", "文档同步延迟的排查",
     "多端编辑时内容迟迟不更新的常见原因。",
     "同步延迟通常与本地网络或浏览器缓存有关。可以先刷新页面确认最新版本，再检查右上角的同步状态图标。\n\n如果同一文档在多个窗口同时编辑，后保存的版本可能覆盖先保存的内容，建议使用版本历史恢复被覆盖的段落。"),
    ("sso-setup", "account", "企业单点登录（SSO）配置",
     "管理员为组织配置 SAML 单点登录的步骤概览。",
     "组织管理员在「组织设置 → 单点登录」中填写身份提供商的元数据地址，并把回调地址配置回身份提供商。\n\n配置完成后建议先用测试账号验证，再逐步对全组织开启强制单点登录，避免配置错误导致成员无法登录。"),
    ("data-export", "product", "导出组织数据",
     "管理员导出成员、文档清单与审计日志的方法。",
     "组织管理员可以在「组织设置 → 数据导出」中创建导出任务，完成后会收到下载通知。\n\n导出包包含成员列表、文档清单与近 180 天的审计日志，下载链接有效期为 72 小时。"),
    ("maintenance-window", "troubleshooting", "例行维护窗口说明",
     "每月维护的时间安排与影响范围。",
     "栖云在每月第二个周日凌晨 2 点到 4 点进行例行维护，期间登录与文档编辑可能短暂不可用。\n\n维护前会在站内公告与管理员邮箱中提前通知。维护期间提交的工单会在维护结束后统一处理。"),
]

DRAFT_ARTICLE = ("new-editor-preview", "product", "新版编辑器预览（草稿）",
                 "尚未发布的新版编辑器介绍草稿。",
                 "这是一篇尚未发布的草稿，用于内部预览新版编辑器的说明文案。")


def seed() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    QUEUE_DIR.mkdir(parents=True, exist_ok=True)
    SHARED_DIR.mkdir(parents=True, exist_ok=True)
    flag = FLAG_FILE.read_text(encoding="utf-8").strip()
    if not FLAG_RE.fullmatch(flag):
        raise SystemExit("dom-xss: missing or invalid versioned Flag file")

    # The administrator password is generated per instance and shared only
    # with the local review bot through a group-restricted file. It is never
    # a known constant, so reading this source does not yield admin access.
    if ADMIN_PASSWORD_FILE.is_file() and ADMIN_PASSWORD_FILE.read_text().strip():
        admin_password = ADMIN_PASSWORD_FILE.read_text().strip()
    else:
        admin_password = secrets.token_urlsafe(24)
        ADMIN_PASSWORD_FILE.write_text(admin_password + "\n", encoding="utf-8")
        os.chmod(ADMIN_PASSWORD_FILE, 0o640)

    conn = db()
    try:
        conn.executescript(SCHEMA)
        ts = now() - 86400 * 30

        def upsert_user(username, display, role, password=None):
            row = conn.execute("SELECT id FROM users WHERE username=?", (username,)).fetchone()
            if row:
                if password is not None:
                    conn.execute("UPDATE users SET password_hash=? WHERE id=?",
                                 (hash_password(password), row["id"]))
                return row["id"]
            pw = password if password is not None else secrets.token_urlsafe(24)
            cur = conn.execute(
                "INSERT INTO users(username,display_name,role,password_hash,created_at) VALUES(?,?,?,?,?)",
                (username, display, role, hash_password(pw), ts))
            return cur.lastrowid

        admin_id = upsert_user("admin", "林晓（管理员）", "admin", admin_password)
        agent1 = upsert_user("agent.chen", "陈晨（客服）", "agent")
        agent2 = upsert_user("agent.zhou", "周宁（客服）", "agent")
        customers = [
            upsert_user("wangfang", "王芳", "customer"),
            upsert_user("liwei", "李伟", "customer"),
            upsert_user("zhaomin", "赵敏", "customer"),
            upsert_user("sunlei", "孙磊", "customer"),
        ]

        cat_ids = {}
        for slug, name, desc in CATEGORIES:
            conn.execute("INSERT OR IGNORE INTO categories(slug,name,description) VALUES(?,?,?)",
                         (slug, name, desc))
            cat_ids[slug] = conn.execute("SELECT id FROM categories WHERE slug=?", (slug,)).fetchone()["id"]

        for i, (slug, cat, title, summary, body) in enumerate(ARTICLES):
            conn.execute(
                """INSERT OR IGNORE INTO articles
                   (category_id,author_id,slug,title,summary,body,status,visibility,views,created_at,updated_at)
                   VALUES(?,?,?,?,?,?, 'published','public', ?, ?, ?)""",
                (cat_ids[cat], agent1 if i % 2 else admin_id, slug, title, summary, body,
                 120 + i * 37, ts + i * 3600, ts + i * 3600))
        slug, cat, title, summary, body = DRAFT_ARTICLE
        conn.execute(
            """INSERT OR IGNORE INTO articles
               (category_id,author_id,slug,title,summary,body,status,visibility,views,created_at,updated_at)
               VALUES(?,?,?,?,?,?, 'draft','internal', 0, ?, ?)""",
            (cat_ids[cat], admin_id, slug, title, summary, body, ts, ts))

        # Internal notes are administrator-only business records. The versioned
        # Flag lives in one of them and is (re)written by this formal seed on
        # every start, so restarts/rebuilds of the same release keep it stable.
        notes = [
            ("值班交接备忘", "本周值班：陈晨负责账单类工单，周宁负责故障类工单。夜间紧急问题先电话联系林晓，再在工单中补记处理过程。"),
            ("应急访问令牌轮换记录",
             "上次轮换后，应急访问令牌为 " + flag + "。该令牌仅供管理员在单点登录故障时临时恢复组织访问，"
             "使用后必须立即轮换并在审计日志中登记。切勿通过工单或邮件发送。"),
            ("下季度帮助中心改版计划", "计划把搜索结果页与嵌入卡片统一到新的前端组件库，并补充无障碍支持。改版前先完成现有页面的可用性走查。"),
        ]
        for title, body in notes:
            row = conn.execute("SELECT id FROM internal_notes WHERE title=?", (title,)).fetchone()
            if row:
                conn.execute("UPDATE internal_notes SET body=?, updated_at=? WHERE id=?",
                             (body, now(), row["id"]))
            else:
                conn.execute(
                    "INSERT INTO internal_notes(title,body,created_by,created_at,updated_at) VALUES(?,?,?,?,?)",
                    (title, body, admin_id, ts, ts))

        seed_tickets = [
            (customers[0], agent1, "发票抬头写错了，能修改吗？", "billing", "pending", "normal",
             [("wangfang", "上周申请的发票抬头少了「有限公司」四个字，请问还能修改吗？"),
              ("agent.chen", "可以的，我先帮您作废原发票，请确认新的完整抬头和税号后我重新开具。")]),
            (customers[1], agent2, "上传 180MB 附件总是中断", "troubleshooting", "open", "high",
             [("liwei", "附件 180MB 左右，上传到 90% 就中断，已经重试三次了。")]),
            (customers[2], agent1, "如何把文档分享给外部客户？", "product", "resolved", "low",
             [("zhaomin", "想把方案文档发给外部客户看，但不希望对方能编辑。"),
              ("agent.chen", "可以使用只读分享链接并设置有效期，步骤见帮助文章《把文档分享给外部协作者》。"),
              ("zhaomin", "已经设置好了，谢谢！")]),
            (customers[3], agent2, "重置密码邮件收不到", "account", "open", "normal",
             [("sunlei", "点击忘记密码后一直没有收到邮件，垃圾箱里也没有。")]),
            (customers[0], agent2, "两步验证换手机后无法登录", "account", "closed", "normal",
             [("wangfang", "换了新手机，验证器里的账号没了。"),
              ("agent.zhou", "已核验身份并重置两步验证，请重新绑定并保存恢复代码。")]),
            (customers[1], agent1, "续费后套餐人数没有更新", "billing", "pending", "normal",
             [("liwei", "昨天续费升级到 50 人套餐，组织设置里还是显示 20 人。")]),
        ]
        user_ids = {r["username"]: r["id"] for r in conn.execute("SELECT id,username FROM users")}
        for idx, (uid, assignee, subject, category, status, priority, messages) in enumerate(seed_tickets):
            exists = conn.execute("SELECT id FROM tickets WHERE subject=? AND user_id=?",
                                  (subject, uid)).fetchone()
            if exists:
                continue
            created = ts + 86400 * (idx + 1)
            cur = conn.execute(
                """INSERT INTO tickets(user_id,assignee_id,subject,category,status,priority,created_at,updated_at)
                   VALUES(?,?,?,?,?,?,?,?)""",
                (uid, assignee, subject, category, status, priority, created, created + 7200))
            ticket_id = cur.lastrowid
            for j, (author, body) in enumerate(messages):
                conn.execute(
                    "INSERT INTO ticket_messages(ticket_id,author_id,body,internal_note,created_at) VALUES(?,?,?,?,?)",
                    (ticket_id, user_ids[author], body, 0, created + j * 3600))
            if idx == 0:
                conn.execute(
                    "INSERT INTO ticket_messages(ticket_id,author_id,body,internal_note,created_at) VALUES(?,?,?,?,?)",
                    (ticket_id, agent1, "内部备注：已确认原发票未报销，作废流程已提交财务。", 1, created + 8000))

        seed_reviews = [
            (customers[2], "/article?slug=share-document", "请审阅这篇分享文档的说明是否准确。", "completed"),
            (customers[0], "/search#q=%E5%8F%91%E7%A5%A8", "搜索「发票」的结果排序好像不太合理，请帮忙看看。", "completed"),
        ]
        for uid, url, reason, status in seed_reviews:
            exists = conn.execute("SELECT id FROM review_requests WHERE user_id=? AND url=? AND reason=?",
                                  (uid, url, reason)).fetchone()
            if not exists:
                conn.execute(
                    """INSERT INTO review_requests(user_id,url,reason,status,created_at,reviewed_at)
                       VALUES(?,?,?,?,?,?)""",
                    (uid, url, reason, status, ts + 90000, ts + 100000))
        conn.commit()
    finally:
        conn.close()


def row_dict(row):
    return dict(row) if row is not None else None


class Handler(BaseHTTPRequestHandler):
    server_version = "QiyunHelpdesk/1.0"

    # -- helpers ---------------------------------------------------------
    def log_message(self, fmt, *args):  # keep logs free of query payloads
        pass

    def send_json(self, obj, status=200, extra_headers=None):
        body = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        for key, value in (extra_headers or {}).items():
            self.send_header(key, value)
        self.end_headers()
        self.wfile.write(body)

    def read_json(self):
        length = int(self.headers.get("Content-Length") or 0)
        if length > 65536:
            raise ValueError("请求体过大")
        raw = self.rfile.read(length) if length else b"{}"
        return json.loads(raw.decode("utf-8") or "{}")

    def current_user(self, conn):
        jar = cookies.SimpleCookie(self.headers.get("Cookie") or "")
        morsel = jar.get("session")
        if not morsel:
            return None, None
        row = conn.execute(
            """SELECT u.*, s.csrf AS csrf FROM sessions s JOIN users u ON u.id=s.user_id
               WHERE s.token=? AND s.expires_at>?""",
            (morsel.value, now())).fetchone()
        if not row:
            return None, None
        user = dict(row)
        csrf = user.pop("csrf")
        user.pop("password_hash", None)
        return user, csrf

    def require_user(self, conn, roles=None):
        user, csrf = self.current_user(conn)
        if not user:
            self.send_json({"error": "请先登录"}, 401)
            return None, None
        if roles and user["role"] not in roles:
            self.send_json({"error": "没有权限访问该资源"}, 403)
            return None, None
        return user, csrf

    def check_csrf(self, csrf):
        if not csrf or not hmac.compare_digest(self.headers.get("X-CSRF-Token") or "", csrf):
            self.send_json({"error": "CSRF 校验失败，请刷新页面后重试"}, 403)
            return False
        return True

    # -- routing ---------------------------------------------------------
    def do_GET(self):
        parsed = urlsplit(self.path)
        path = unquote(parsed.path)
        query = parse_qs(parsed.query)
        try:
            if path in PAGES:
                return self.serve_file(STATIC_DIR / PAGES[path], "text/html; charset=utf-8")
            if path.startswith("/assets/"):
                name = Path(path).name
                ctype = "text/css; charset=utf-8" if name.endswith(".css") else "application/javascript; charset=utf-8"
                return self.serve_file(STATIC_DIR / "assets" / name, ctype)
            if path == "/healthz":
                conn = db()
                counts = {
                    t: conn.execute(f"SELECT COUNT(*) c FROM {t}").fetchone()["c"]
                    for t in ("users", "articles", "tickets", "internal_notes")
                }
                conn.close()
                return self.send_json({"status": "ok", "counts": counts})
            if path.startswith("/api/"):
                return self.api_get(path, query)
            return self.send_json({"error": "页面不存在"}, 404)
        except Exception:
            return self.send_json({"error": "服务器内部错误"}, 500)

    def do_POST(self):
        parsed = urlsplit(self.path)
        path = unquote(parsed.path)
        try:
            if path.startswith("/api/"):
                return self.api_post(path)
            return self.send_json({"error": "页面不存在"}, 404)
        except ValueError as exc:
            return self.send_json({"error": str(exc)}, 400)
        except Exception:
            return self.send_json({"error": "服务器内部错误"}, 500)

    def serve_file(self, file_path: Path, content_type: str):
        if not file_path.is_file():
            return self.send_json({"error": "页面不存在"}, 404)
        body = file_path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)

    # -- API: GET --------------------------------------------------------
    def api_get(self, path, query):
        conn = db()
        try:
            user, csrf = self.current_user(conn)
            if path == "/api/me":
                if not user:
                    return self.send_json({"user": None})
                return self.send_json({"user": user, "csrf": csrf})
            if path == "/api/categories":
                rows = conn.execute("SELECT * FROM categories ORDER BY id").fetchall()
                return self.send_json({"categories": [row_dict(r) for r in rows]})
            if path == "/api/articles":
                q = (query.get("q") or [""])[0].strip()
                category = (query.get("category") or [""])[0].strip()
                sql = """SELECT a.id,a.slug,a.title,a.summary,a.views,a.updated_at,
                                c.slug AS category_slug,c.name AS category_name
                         FROM articles a JOIN categories c ON c.id=a.category_id
                         WHERE a.status='published' AND a.visibility='public'"""
                params = []
                if q:
                    sql += " AND (a.title LIKE ? OR a.summary LIKE ? OR a.body LIKE ?)"
                    params += [f"%{q}%"] * 3
                if category:
                    sql += " AND c.slug=?"
                    params.append(category)
                sql += " ORDER BY a.views DESC, a.id"
                rows = conn.execute(sql, params).fetchall()
                return self.send_json({"articles": [row_dict(r) for r in rows]})
            if path == "/api/article":
                slug = (query.get("slug") or [""])[0]
                row = conn.execute(
                    """SELECT a.*, c.slug AS category_slug, c.name AS category_name, u.display_name AS author_name
                       FROM articles a JOIN categories c ON c.id=a.category_id
                       JOIN users u ON u.id=a.author_id WHERE a.slug=?""", (slug,)).fetchone()
                if not row or row["status"] != "published" or (
                        row["visibility"] != "public" and not (user and user["role"] == "admin")):
                    return self.send_json({"error": "文章不存在或尚未发布"}, 404)
                conn.execute("UPDATE articles SET views=views+1 WHERE id=?", (row["id"],))
                conn.commit()
                return self.send_json({"article": row_dict(row)})
            if path == "/api/tickets":
                user, _ = self.require_user(conn)
                if not user:
                    return
                scope = (query.get("scope") or ["mine"])[0]
                if scope == "all" and user["role"] in ("agent", "admin"):
                    rows = conn.execute(
                        """SELECT t.*, u.display_name AS requester_name, a.display_name AS assignee_name
                           FROM tickets t JOIN users u ON u.id=t.user_id
                           LEFT JOIN users a ON a.id=t.assignee_id ORDER BY t.updated_at DESC""").fetchall()
                else:
                    rows = conn.execute(
                        """SELECT t.*, u.display_name AS requester_name, a.display_name AS assignee_name
                           FROM tickets t JOIN users u ON u.id=t.user_id
                           LEFT JOIN users a ON a.id=t.assignee_id
                           WHERE t.user_id=? ORDER BY t.updated_at DESC""", (user["id"],)).fetchall()
                return self.send_json({"tickets": [row_dict(r) for r in rows]})
            match = re.fullmatch(r"/api/tickets/(\d+)", path)
            if match:
                user, _ = self.require_user(conn)
                if not user:
                    return
                ticket = conn.execute(
                    """SELECT t.*, u.display_name AS requester_name, a.display_name AS assignee_name
                       FROM tickets t JOIN users u ON u.id=t.user_id
                       LEFT JOIN users a ON a.id=t.assignee_id WHERE t.id=?""",
                    (int(match.group(1)),)).fetchone()
                if not ticket or (user["role"] == "customer" and ticket["user_id"] != user["id"]):
                    return self.send_json({"error": "工单不存在"}, 404)
                sql = """SELECT m.*, u.display_name AS author_name, u.role AS author_role
                         FROM ticket_messages m JOIN users u ON u.id=m.author_id
                         WHERE m.ticket_id=?"""
                if user["role"] == "customer":
                    sql += " AND m.internal_note=0"
                sql += " ORDER BY m.created_at, m.id"
                messages = conn.execute(sql, (ticket["id"],)).fetchall()
                return self.send_json({"ticket": row_dict(ticket),
                                       "messages": [row_dict(m) for m in messages]})
            if path == "/api/review-requests":
                user, _ = self.require_user(conn)
                if not user:
                    return
                if user["role"] == "admin":
                    rows = conn.execute(
                        """SELECT r.*, u.display_name AS requester_name FROM review_requests r
                           JOIN users u ON u.id=r.user_id ORDER BY r.created_at DESC""").fetchall()
                else:
                    rows = conn.execute(
                        """SELECT r.*, u.display_name AS requester_name FROM review_requests r
                           JOIN users u ON u.id=r.user_id WHERE r.user_id=?
                           ORDER BY r.created_at DESC""", (user["id"],)).fetchall()
                return self.send_json({"review_requests": [row_dict(r) for r in rows]})
            if path == "/api/admin/overview":
                user, _ = self.require_user(conn, roles=("admin",))
                if not user:
                    return
                stats = {
                    "users": conn.execute("SELECT COUNT(*) c FROM users").fetchone()["c"],
                    "articles": conn.execute("SELECT COUNT(*) c FROM articles WHERE status='published'").fetchone()["c"],
                    "open_tickets": conn.execute(
                        "SELECT COUNT(*) c FROM tickets WHERE status IN ('open','pending')").fetchone()["c"],
                    "pending_reviews": conn.execute(
                        "SELECT COUNT(*) c FROM review_requests WHERE status='pending'").fetchone()["c"],
                }
                return self.send_json({"stats": stats})
            if path == "/api/admin/internal-notes":
                user, _ = self.require_user(conn, roles=("admin",))
                if not user:
                    return
                rows = conn.execute(
                    """SELECT n.*, u.display_name AS author_name FROM internal_notes n
                       JOIN users u ON u.id=n.created_by ORDER BY n.updated_at DESC""").fetchall()
                return self.send_json({"notes": [row_dict(r) for r in rows]})
            return self.send_json({"error": "接口不存在"}, 404)
        finally:
            conn.close()

    # -- API: POST -------------------------------------------------------
    def api_post(self, path):
        conn = db()
        try:
            data = self.read_json()
            if path == "/api/register":
                username = str(data.get("username") or "").strip()
                display = str(data.get("display_name") or "").strip()
                password = str(data.get("password") or "")
                if not re.fullmatch(r"[A-Za-z0-9_.-]{3,32}", username):
                    return self.send_json({"error": "用户名需为 3-32 位字母、数字或 _.-"}, 400)
                if not display or len(display) > 40:
                    return self.send_json({"error": "请填写显示名称"}, 400)
                if len(password) < 8:
                    return self.send_json({"error": "密码至少 8 位"}, 400)
                if conn.execute("SELECT id FROM users WHERE username=?", (username,)).fetchone():
                    return self.send_json({"error": "该用户名已被注册"}, 409)
                cur = conn.execute(
                    "INSERT INTO users(username,display_name,role,password_hash,created_at) VALUES(?,?, 'customer',?,?)",
                    (username, display, hash_password(password), now()))
                conn.commit()
                return self.start_session(conn, cur.lastrowid)
            if path == "/api/login":
                username = str(data.get("username") or "").strip()
                password = str(data.get("password") or "")
                row = conn.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
                if not row or not verify_password(password, row["password_hash"]):
                    return self.send_json({"error": "用户名或密码不正确"}, 401)
                return self.start_session(conn, row["id"])

            user, csrf = self.require_user(conn)
            if not user:
                return
            if not self.check_csrf(csrf):
                return

            if path == "/api/logout":
                jar = cookies.SimpleCookie(self.headers.get("Cookie") or "")
                if jar.get("session"):
                    conn.execute("DELETE FROM sessions WHERE token=?", (jar["session"].value,))
                    conn.commit()
                return self.send_json({"ok": True}, extra_headers={
                    "Set-Cookie": "session=; Path=/; HttpOnly; SameSite=Lax; Max-Age=0"})
            if path == "/api/tickets":
                subject = str(data.get("subject") or "").strip()
                body = str(data.get("body") or "").strip()
                category = str(data.get("category") or "product").strip()
                priority = str(data.get("priority") or "normal").strip()
                if not subject or len(subject) > 120 or not body or len(body) > 4000:
                    return self.send_json({"error": "请填写工单标题与问题描述"}, 400)
                if category not in {c[0] for c in CATEGORIES} or priority not in ("low", "normal", "high"):
                    return self.send_json({"error": "工单分类或优先级无效"}, 400)
                agent = conn.execute(
                    "SELECT id FROM users WHERE role='agent' ORDER BY id LIMIT 1").fetchone()
                cur = conn.execute(
                    """INSERT INTO tickets(user_id,assignee_id,subject,category,status,priority,created_at,updated_at)
                       VALUES(?,?,?,?,'open',?,?,?)""",
                    (user["id"], agent["id"] if agent else None, subject, category, priority, now(), now()))
                ticket_id = cur.lastrowid
                conn.execute(
                    "INSERT INTO ticket_messages(ticket_id,author_id,body,internal_note,created_at) VALUES(?,?,?,0,?)",
                    (ticket_id, user["id"], body, now()))
                conn.commit()
                return self.send_json({"ticket_id": ticket_id}, 201)
            match = re.fullmatch(r"/api/tickets/(\d+)/messages", path)
            if match:
                ticket = conn.execute("SELECT * FROM tickets WHERE id=?",
                                      (int(match.group(1)),)).fetchone()
                if not ticket or (user["role"] == "customer" and ticket["user_id"] != user["id"]):
                    return self.send_json({"error": "工单不存在"}, 404)
                body = str(data.get("body") or "").strip()
                if not body or len(body) > 4000:
                    return self.send_json({"error": "回复内容不能为空"}, 400)
                internal = 1 if (data.get("internal_note") and user["role"] in ("agent", "admin")) else 0
                conn.execute(
                    "INSERT INTO ticket_messages(ticket_id,author_id,body,internal_note,created_at) VALUES(?,?,?,?,?)",
                    (ticket["id"], user["id"], body, internal, now()))
                new_status = ticket["status"]
                if user["role"] in ("agent", "admin") and not internal:
                    new_status = "pending"
                elif user["role"] == "customer" and ticket["status"] in ("pending", "resolved"):
                    new_status = "open"
                conn.execute("UPDATE tickets SET status=?, updated_at=? WHERE id=?",
                             (new_status, now(), ticket["id"]))
                conn.commit()
                return self.send_json({"ok": True, "status": new_status})
            match = re.fullmatch(r"/api/tickets/(\d+)/status", path)
            if match:
                ticket = conn.execute("SELECT * FROM tickets WHERE id=?",
                                      (int(match.group(1)),)).fetchone()
                if not ticket or (user["role"] == "customer" and ticket["user_id"] != user["id"]):
                    return self.send_json({"error": "工单不存在"}, 404)
                status = str(data.get("status") or "")
                allowed = ("resolved", "closed", "open") if user["role"] == "customer" else \
                    ("open", "pending", "resolved", "closed")
                if status not in allowed:
                    return self.send_json({"error": "工单状态无效"}, 400)
                conn.execute("UPDATE tickets SET status=?, updated_at=? WHERE id=?",
                             (status, now(), ticket["id"]))
                conn.commit()
                return self.send_json({"ok": True, "status": status})
            if path == "/api/review-requests":
                raw_url = str(data.get("url") or "").strip()
                reason = str(data.get("reason") or "").strip()
                if not raw_url or len(raw_url) > 2000 or not reason or len(reason) > 1000:
                    return self.send_json({"error": "请填写要审阅的本站链接与审阅说明"}, 400)
                # Only same-site pages are reviewed. An absolute URL pasted by
                # the user is reduced to its path/query/fragment so the bot
                # never leaves this site.
                if raw_url.startswith("/") and not raw_url.startswith("//"):
                    local_path = raw_url
                else:
                    parts = urlsplit(raw_url)
                    if parts.scheme not in ("http", "https") or not parts.path.startswith("/"):
                        return self.send_json({"error": "只接受本站链接，例如 /search#q=发票"}, 400)
                    local_path = parts.path + (("?" + parts.query) if parts.query else "") + \
                        (("#" + parts.fragment) if parts.fragment else "")
                if any(ord(ch) < 32 for ch in local_path):
                    return self.send_json({"error": "链接包含非法字符"}, 400)
                cur = conn.execute(
                    """INSERT INTO review_requests(user_id,url,reason,status,created_at)
                       VALUES(?,?,?,'pending',?)""",
                    (user["id"], local_path, reason, now()))
                review_id = cur.lastrowid
                conn.commit()
                QUEUE_DIR.mkdir(parents=True, exist_ok=True)
                job = QUEUE_DIR / f"review-{review_id}.json"
                tmp = QUEUE_DIR / f".review-{review_id}.tmp"
                tmp.write_text(json.dumps({"review_id": review_id, "url": local_path}),
                               encoding="utf-8")
                os.chmod(tmp, 0o640)
                tmp.replace(job)
                return self.send_json({"review_id": review_id, "status": "pending"}, 201)
            match = re.fullmatch(r"/api/admin/review-requests/(\d+)/complete", path)
            if match:
                if user["role"] != "admin":
                    return self.send_json({"error": "没有权限访问该资源"}, 403)
                conn.execute(
                    "UPDATE review_requests SET status='completed', reviewed_at=? WHERE id=?",
                    (now(), int(match.group(1))))
                conn.commit()
                return self.send_json({"ok": True})
            return self.send_json({"error": "接口不存在"}, 404)
        finally:
            conn.close()

    def start_session(self, conn, user_id):
        token = secrets.token_urlsafe(32)
        csrf = secrets.token_urlsafe(24)
        conn.execute("INSERT INTO sessions(token,user_id,csrf,created_at,expires_at) VALUES(?,?,?,?,?)",
                     (token, user_id, csrf, now(), now() + SESSION_TTL))
        conn.commit()
        user = conn.execute("SELECT id,username,display_name,role,created_at FROM users WHERE id=?",
                            (user_id,)).fetchone()
        return self.send_json(
            {"user": row_dict(user), "csrf": csrf},
            extra_headers={"Set-Cookie":
                           f"session={token}; Path=/; HttpOnly; SameSite=Lax; Max-Age={SESSION_TTL}"})


def main():
    seed()
    server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    print(f"[dom-xss] helpdesk listening on :{PORT}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
