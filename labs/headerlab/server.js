const crypto = require("node:crypto");
const path = require("node:path");
const express = require("express");
const session = require("express-session");
const methodOverride = require("method-override");
const bcrypt = require("bcryptjs");
const db = require("./db");

const app = express();
const port = Number(process.env.PORT || 3000);
const sessionSecret = process.env.SESSION_SECRET || "local-headerlab-session-secret";
app.disable("x-powered-by");
app.set("view engine", "ejs");
app.set("views", path.join(__dirname, "views"));
app.set("trust proxy", false);

app.use(express.urlencoded({ extended: false, limit: "1mb" }));
app.use(express.json({ limit: "1mb" }));
app.use(methodOverride("X-HTTP-Method-Override"));
app.use(session({
  name: "headerlab.sid",
  secret: sessionSecret,
  resave: false,
  saveUninitialized: false,
  cookie: { httpOnly: true, sameSite: "lax", secure: false, maxAge: 4 * 60 * 60 * 1000 }
}));
app.use((req, res, next) => {
  if (req.hostname === "headerlab.test" || req.hostname.endsWith(".headerlab.test")) req.session.cookie.domain = ".headerlab.test";
  next();
});
app.use("/assets", express.static(path.join(__dirname, "public")));

function currentUser(req) {
  if (!req.session.userId) return null;
  return db.prepare("SELECT id,username,email,role,team_id,display_name FROM users WHERE id=?").get(req.session.userId) || null;
}
function requireLogin(req, res, next) {
  req.user = currentUser(req);
  if (!req.user) return res.redirect("/login");
  next();
}
function requireAdmin(req, res, next) {
  req.user = currentUser(req);
  if (!req.user || req.user.role !== "admin") return res.status(403).render("error", { title: "没有权限", message: "此区域仅对平台管理员开放。", user: req.user });
  next();
}
function clientAddress(req) {
  // Training flaw: the application trusts the left-most user-supplied X-Forwarded-For value.
  return String(req.get("X-Forwarded-For") || req.socket.remoteAddress || "unknown").split(",")[0].trim();
}
function recordAudit(req, action, details) {
  db.prepare("INSERT INTO audit_events(actor_id,action,details,client_ip,user_agent) VALUES(?,?,?,?,?)")
    .run(req.session.userId || null, action, details, clientAddress(req), req.get("User-Agent") || "");
}
function page(req, res, title, view, data = {}) {
  res.render(view, { title, user: currentUser(req), ...data });
}

app.get("/health", (req, res) => res.type("text").send("ok"));

app.get("/", (req, res) => {
  if (req.hostname === "attacker.headerlab.test") return page(req, res, "供应商支持门户", "attacker");
  const announcements = db.prepare("SELECT slug,title,body,created_at FROM announcements WHERE visibility='public' ORDER BY id DESC").all();
  page(req, res, "工作空间", "home", { announcements });
});

app.get("/login", (req, res) => page(req, res, "登录", "login", { error: null }));
app.post("/login", (req, res) => {
  const username = String(req.body.username || "").trim();
  const password = String(req.body.password || "");
  const ip = clientAddress(req);
  const recent = db.prepare("SELECT COUNT(*) AS count FROM audit_events WHERE action='login_failed' AND client_ip=? AND created_at >= datetime('now','-10 minutes')").get(ip).count;
  if (recent >= 5) return res.status(429).render("login", { title: "登录", user: null, error: "尝试次数过多，请稍后再试。" });

  const user = db.prepare("SELECT * FROM users WHERE username=?").get(username);
  if (!user || !bcrypt.compareSync(password, user.password_hash)) {
    recordAudit(req, "login_failed", `账号 ${username} 登录失败`);
    return res.status(401).render("login", { title: "登录", user: null, error: "账号或密码不正确。" });
  }
  req.session.userId = user.id;
  recordAudit(req, "login_success", `用户 ${username} 登录成功`);
  res.redirect("/dashboard");
});
app.post("/logout", requireLogin, (req, res) => {
  recordAudit(req, "logout", "用户退出登录");
  req.session.destroy(() => res.redirect("/"));
});

app.get("/dashboard", requireLogin, (req, res) => {
  const projects = db.prepare("SELECT p.*,t.name AS team_name FROM projects p JOIN teams t ON t.id=p.team_id WHERE p.team_id=? ORDER BY p.id").all(req.user.team_id);
  const notifications = db.prepare("SELECT * FROM notifications WHERE user_id=? ORDER BY id DESC").all(req.user.id);
  page(req, res, "工作台", "dashboard", { projects, notifications });
});

app.get("/projects", requireLogin, (req, res) => {
  const projects = db.prepare("SELECT p.*,t.name AS team_name FROM projects p JOIN teams t ON t.id=p.team_id WHERE p.team_id=? ORDER BY p.id").all(req.user.team_id);
  page(req, res, "项目", "projects", { projects });
});
app.get("/projects/:id", requireLogin, (req, res) => {
  const project = db.prepare("SELECT p.*,t.name AS team_name,u.display_name AS owner_name FROM projects p JOIN teams t ON t.id=p.team_id JOIN users u ON u.id=p.owner_id WHERE p.id=? AND p.team_id=?").get(Number(req.params.id), req.user.team_id);
  if (!project) return res.status(404).render("error", { title: "项目不存在", message: "没有找到该项目。", user: req.user });
  const tasks = db.prepare("SELECT tasks.*,users.display_name AS assignee_name FROM tasks LEFT JOIN users ON users.id=tasks.assignee_id WHERE project_id=? ORDER BY id").all(project.id);
  page(req, res, project.name, "project", { project, tasks });
});

app.get("/tasks", requireLogin, (req, res) => {
  const tasks = db.prepare("SELECT tasks.*,projects.name AS project_name FROM tasks JOIN projects ON projects.id=tasks.project_id WHERE projects.team_id=? ORDER BY tasks.id").all(req.user.team_id);
  page(req, res, "任务", "tasks", { tasks });
});
app.post("/tasks/:id/status", requireLogin, (req, res) => {
  const task = db.prepare("SELECT tasks.* FROM tasks JOIN projects ON projects.id=tasks.project_id WHERE tasks.id=? AND projects.team_id=?").get(Number(req.params.id), req.user.team_id);
  if (!task) return res.sendStatus(404);
  const status = ["open","in_progress","done"].includes(req.body.status) ? req.body.status : task.status;
  db.prepare("UPDATE tasks SET status=? WHERE id=?").run(status, task.id);
  recordAudit(req, "task_status_changed", `任务 #${task.id} 状态更新为 ${status}`);
  res.redirect("/tasks");
});

app.get("/files", requireLogin, (req, res) => {
  const files = db.prepare("SELECT files.*,users.display_name AS owner_name FROM files JOIN users ON users.id=files.owner_id WHERE files.visibility='public' OR files.owner_id=? OR ?='admin' ORDER BY files.id").all(req.user.id, req.user.role);
  page(req, res, "文件", "files", { files });
});

app.get("/announcements/:slug", (req, res) => {
  const announcement = db.prepare("SELECT * FROM announcements WHERE slug=? AND visibility='public'").get(req.params.slug);
  if (!announcement) return res.status(404).render("error", { title: "公告不存在", message: "没有找到该公告。", user: null });
  // Training flaw: the absolute canonical URL trusts the forwarded host header.
  const forwardedHost = req.get("X-Forwarded-Host") || req.get("Host");
  const forwardedProto = req.get("X-Forwarded-Proto") || req.protocol;
  res.set("Cache-Control", "public, max-age=30");
  page(req, res, announcement.title, "announcement", {
    announcement,
    canonicalUrl: `${forwardedProto}://${forwardedHost}/announcements/${announcement.slug}`
  });
});

app.get("/reset-password", (req, res) => page(req, res, "账号恢复", "reset", { message: null }));
app.post("/reset-password", (req, res) => {
  const email = String(req.body.email || "").trim().toLowerCase();
  const user = db.prepare("SELECT id FROM users WHERE lower(email)=?").get(email);
  if (user) {
    const token = crypto.randomBytes(18).toString("hex");
    // Training flaw: forwarded host/proto are trusted when generating an absolute reset URL.
    const host = req.get("X-Forwarded-Host") || req.get("Host");
    const proto = req.get("X-Forwarded-Proto") || req.protocol;
    const resetUrl = `${proto}://${host}/reset/${token}`;
    db.prepare("INSERT INTO password_resets(user_id,token,reset_url) VALUES(?,?,?)").run(user.id, token, resetUrl);
    db.prepare("INSERT INTO notifications(user_id,title,body) VALUES(?,?,?)").run(user.id, "账号恢复请求已创建", "平台支持已收到你的账号恢复请求。请联系支持团队完成身份核验。");
    recordAudit(req, "password_reset_requested", `为用户 #${user.id} 创建账号恢复链接`);
  }
  page(req, res, "账号恢复", "reset", { message: "如果该邮箱对应有效账号，恢复说明将发送到站内通知。" });
});
app.get("/reset/:token", (req, res) => {
  const reset = db.prepare("SELECT password_resets.*,users.username FROM password_resets JOIN users ON users.id=password_resets.user_id WHERE token=? AND used_at IS NULL").get(req.params.token);
  if (!reset) return res.status(404).render("error", { title: "链接无效", message: "账号恢复链接无效或已使用。", user: null });
  page(req, res, "重置密码", "reset-token", { reset });
});

app.get("/api/profile/private-note", requireLogin, (req, res) => {
  const origin = req.get("Origin") || "";
  // Training flaw: suffix check accepts attacker-controlled sibling domains.
  if (origin.endsWith("headerlab.test")) {
    res.set("Access-Control-Allow-Origin", origin);
    res.set("Access-Control-Allow-Credentials", "true");
    res.set("Vary", "Origin");
  }
  const note = db.prepare("SELECT note FROM private_notes WHERE user_id=?").get(req.user.id);
  res.json({ username: req.user.username, note: note?.note || "" });
});
app.options("/api/profile/private-note", (req, res) => {
  const origin = req.get("Origin") || "";
  if (origin.endsWith("headerlab.test")) {
    res.set("Access-Control-Allow-Origin", origin);
    res.set("Access-Control-Allow-Credentials", "true");
    res.set("Access-Control-Allow-Headers", "Content-Type");
    res.set("Access-Control-Allow-Methods", "GET, OPTIONS");
  }
  res.sendStatus(204);
});

app.get("/admin", requireAdmin, (req, res) => page(req, res, "管理后台", "admin"));
app.get("/admin/audit", requireAdmin, (req, res) => {
  const events = db.prepare("SELECT audit_events.*,users.username,users.display_name FROM audit_events LEFT JOIN users ON users.id=audit_events.actor_id ORDER BY audit_events.id DESC LIMIT 100").all();
  page(req, res, "审计日志", "audit", { events });
});
app.get("/admin/outbox", requireAdmin, (req, res) => {
  const resets = db.prepare("SELECT password_resets.*,users.username,users.email FROM password_resets JOIN users ON users.id=password_resets.user_id ORDER BY password_resets.id DESC LIMIT 50").all();
  page(req, res, "恢复邮件队列", "outbox", { resets });
});

app.get("/api/projects", requireLogin, (req, res) => {
  const projects = db.prepare("SELECT id,name,status FROM projects WHERE team_id=? ORDER BY id").all(req.user.team_id);
  res.json({ projects });
});

app.listen(port, "127.0.0.1", () => {
  console.log(`HeaderLab application listening on 127.0.0.1:${port}`);
});
