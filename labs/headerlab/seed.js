const bcrypt = require("bcryptjs");
const fs = require("node:fs");
const path = require("node:path");
const db = require("./db");

const releasePath = path.join(__dirname, "flags/releases/0.1.0.json");
const release = JSON.parse(fs.readFileSync(releasePath, "utf8"));

const seed = db.transaction(() => {
  db.prepare("INSERT OR IGNORE INTO teams(id,name,description) VALUES(1,?,?)")
    .run("Platform Operations", "负责内部平台、项目交付与基础设施的团队。");
  db.prepare("INSERT OR IGNORE INTO teams(id,name,description) VALUES(2,?,?)")
    .run("Customer Success", "负责客户沟通、知识库和服务交付的团队。");

  const insertUser = db.prepare(`
    INSERT OR IGNORE INTO users(id,username,email,password_hash,role,team_id,display_name)
    VALUES(?,?,?,?,?,?,?)
  `);
  insertUser.run(1, "admin", "admin@headerlab.test", bcrypt.hashSync("HeaderLab-Admin-26!", 10), "admin", 1, "平台管理员");
  insertUser.run(2, "morgan", "morgan@headerlab.test", bcrypt.hashSync("Morgan-Project-26!", 10), "manager", 1, "Morgan Lee");
  insertUser.run(3, "alex", "alex@headerlab.test", bcrypt.hashSync("Alex-Employee-26!", 10), "employee", 1, "Alex Chen");
  insertUser.run(4, "jamie", "jamie@headerlab.test", bcrypt.hashSync("Jamie-Support-26!", 10), "employee", 2, "Jamie Park");

  db.prepare("INSERT OR IGNORE INTO projects(id,team_id,owner_id,name,description,status) VALUES(?,?,?,?,?,?)")
    .run(1, 1, 2, "Gateway Modernization", "统一入口、代理信任边界与服务可观测性改造。", "active");
  db.prepare("INSERT OR IGNORE INTO projects(id,team_id,owner_id,name,description,status) VALUES(?,?,?,?,?,?)")
    .run(2, 2, 4, "Customer Knowledge Base", "整理客户常见问题、操作手册和服务公告。", "active");

  const task = db.prepare("INSERT OR IGNORE INTO tasks(id,project_id,assignee_id,title,description,status,due_date) VALUES(?,?,?,?,?,?,?)");
  task.run(1, 1, 3, "Review forwarded headers", "检查边缘代理传递的客户端身份与外部 URL 信息。", "in_progress", "2026-12-20");
  task.run(2, 1, 2, "Document gateway trust policy", "整理可信代理、Host 与协议头的处理约定。", "open", "2026-12-22");
  task.run(3, 2, 4, "Publish account recovery guide", "更新员工账号恢复流程和联系渠道。", "open", "2026-12-23");

  db.prepare("INSERT OR IGNORE INTO announcements(id,slug,title,body,visibility) VALUES(1,?,?,?,?)")
    .run("gateway-maintenance", "网关维护窗口", "平台网关将于本周末进行维护。维护期间项目列表和通知服务可能短暂不可用。", "public");
  db.prepare("INSERT OR IGNORE INTO announcements(id,slug,title,body,visibility) VALUES(2,?,?,?,?)")
    .run("proxy-guidance", "代理配置指引", "请在接入新服务前确认 Host、Forwarded 和客户端 IP 的信任边界。", "public");

  db.prepare("INSERT OR IGNORE INTO private_notes(id,user_id,note) VALUES(1,?,?,?)")
    .run(1, "Release security review", "仅供平台管理员查看的安全评审记录。");
  db.prepare("INSERT OR IGNORE INTO private_notes(id,user_id,note) VALUES(2,?,?,?)")
    .run(3, "Internal API access review", `Integration review reference: ${release.flags.cors_origin}`);

  db.prepare("INSERT OR IGNORE INTO notifications(id,user_id,title,body) VALUES(1,?,?,?)")
    .run(3, "项目分配", "你已加入 Gateway Modernization 项目。");
  db.prepare("INSERT OR IGNORE INTO notifications(id,user_id,title,body) VALUES(2,?,?,?)")
    .run(4, "知识库更新", "客户知识库已发布新的账号恢复指引。");

  db.prepare("INSERT OR IGNORE INTO files(id,owner_id,name,description,visibility) VALUES(1,?,?,?,?)")
    .run(2, "gateway-trust-policy.pdf", "网关信任边界评审材料（示例记录）。", "team");
  db.prepare("INSERT OR IGNORE INTO files(id,owner_id,name,description,visibility) VALUES(2,?,?,?,?)")
    .run(4, "account-recovery-guide.pdf", "员工账号恢复操作说明。", "team");

  db.prepare("INSERT OR IGNORE INTO webhooks(id,owner_id,name,endpoint,enabled) VALUES(1,?,?,?,1)")
    .run(2, "Build notifications", "https://hooks.headerlab.test/builds");
});

seed();
db.close();
