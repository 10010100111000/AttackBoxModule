#!/usr/bin/env node
// Northgate Books Northgate Books — autonomous SQLi UNION training lab.
// Node.js + PostgreSQL. The book search endpoint below intentionally
// concatenates the keyword into SQL (the training vulnerability);
// every other query is parameterized.
"use strict";
const http = require("http");
const fs = require("fs");
const path = require("path");
const crypto = require("crypto");
const { Pool } = require("pg");

const PORT = parseInt(process.env.PORT || "8080", 10);
const FLAG_DIR = process.env.FLAG_DIR || "/opt/bookstore/private";
const pool = new Pool({
  host: process.env.PGHOST || "127.0.0.1",
  port: parseInt(process.env.PGPORT || "5432", 10),
  user: process.env.PGUSER || "bookstore",
  database: process.env.PGDATABASE || "bookstore",
});
const STATIC = path.join(__dirname, "static");
const PAGES = {
  "/": "index.html", "/books": "books.html", "/book": "book.html",
  "/search": "search.html", "/login": "login.html", "/register": "register.html",
  "/shelf": "shelf.html", "/account": "account.html", "/about": "about.html",
  "/admin": "admin.html",
};
const MIME = { ".html": "text/html; charset=utf-8", ".css": "text/css",
  ".js": "text/javascript", ".txt": "text/plain; charset=utf-8" };

function readFlag(name) {
  const v = fs.readFileSync(path.join(FLAG_DIR, name), "utf8").trim();
  if (!/^TTP\{[a-z2-7]{16}\}$/.test(v)) throw new Error("invalid baked flag " + name);
  return v;
}
const sha256 = (s) => crypto.createHash("sha256").update(s).digest("hex");

async function seed() {
  await pool.query(`
    CREATE TABLE IF NOT EXISTS categories(id SERIAL PRIMARY KEY, slug TEXT UNIQUE, name TEXT, description TEXT);
    CREATE TABLE IF NOT EXISTS books(id SERIAL PRIMARY KEY, title TEXT, author TEXT, category_id INT REFERENCES categories(id),
      price NUMERIC(10,2), stock INT, published_year INT, summary TEXT, isbn TEXT, publisher TEXT);
    CREATE TABLE IF NOT EXISTS users(id SERIAL PRIMARY KEY, username TEXT UNIQUE, display_name TEXT,
      password_hash TEXT, role TEXT DEFAULT 'customer', created_at TIMESTAMPTZ DEFAULT now());
    CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY, user_id INT REFERENCES users(id), created_at TIMESTAMPTZ DEFAULT now());
    CREATE TABLE IF NOT EXISTS shelf(user_id INT REFERENCES users(id), book_id INT REFERENCES books(id), added_at TIMESTAMPTZ DEFAULT now(),
      PRIMARY KEY(user_id, book_id));
    CREATE TABLE IF NOT EXISTS internal_records(id SERIAL PRIMARY KEY, kind TEXT, title TEXT, body TEXT, updated_at TIMESTAMPTZ DEFAULT now());
    CREATE TABLE IF NOT EXISTS staff_migration_accounts(id SERIAL PRIMARY KEY, username TEXT, temp_password TEXT, note TEXT);
    CREATE TABLE IF NOT EXISTS admin_notes(id SERIAL PRIMARY KEY, title TEXT, body TEXT, updated_at TIMESTAMPTZ DEFAULT now());
  `);
  const { rows } = await pool.query("SELECT count(*)::int AS n FROM books");
  if (rows[0].n > 0) return;
  const cats = [["fiction","小说文学","当代小说、经典名著与短篇集"],
    ["tech","计算机技术","编程、系统与数据工程"],
    ["history","历史人文","历史、传记与社会观察"],
    ["life","生活艺术","旅行、美食与摄影"]];
  const catId = {};
  for (const [slug, name, desc] of cats) {
    const r = await pool.query("INSERT INTO categories(slug,name,description) VALUES($1,$2,$3) RETURNING id", [slug, name, desc]);
    catId[slug] = r.rows[0].id;
  }
  const books = [
    ["山外来信","沈既白","fiction",42.00,18,2023,"一封迟到十年的信，牵出小城三代人的故事。","9787020001001","Northgate Press"],
    ["长夜集市","顾清晏","fiction",38.50,12,2022,"夜市摊主与失眠者们的短篇故事集。","9787020001002","Northgate Press"],
    ["河流与桥","陆则明","fiction",45.00,9,2021,"关于迁徙、故乡与重逢的长篇小说。","9787020001003","江河出版社"],
    ["PostgreSQL 实战手册","韩亦舟","tech",89.00,25,2024,"从建模、索引到查询优化的 PostgreSQL 实践指南。","9787115002001","码农书局"],
    ["Node.js 服务端开发","唐一苇","tech",79.00,20,2023,"用 Node.js 构建可靠的 Web 服务与 API。","9787115002002","码农书局"],
    ["数据系统设计","罗景行","tech",99.00,7,2024,"存储、复制与一致性：数据密集型应用的设计方法。","9787115002003","码农书局"],
    ["Web 安全入门","苏蔓","tech",69.00,15,2022,"常见 Web 漏洞原理与防御实践，附实验环境。","9787115002004","码农书局"],
    ["盐与铁：古代财政史","裴松年","history",56.00,11,2020,"从盐铁专卖看古代王朝的财政运转。","9787108003001","史海出版社"],
    ["城墙之内","何静姝","history",48.00,14,2021,"一座古城的街巷、行会与日常生活史。","9787108003002","史海出版社"],
    ["远方的集市","马青山","life",52.00,16,2023,"沿丝路行走的旅行笔记与市集观察。","9787548004001","远方文化"],
    ["一碗人间烟火","白小满","life",36.00,22,2022,"地方小吃的来历与做法，附手绘地图。","9787548004002","远方文化"],
    ["光影练习册","程野","life",64.00,8,2024,"摄影构图与用光的实作练习。","9787548004003","远方文化"],
  ];
  for (const b of books) {
    await pool.query(
      "INSERT INTO books(title,author,category_id,price,stock,published_year,summary,isbn,publisher) VALUES($1,$2,$3,$4,$5,$6,$7,$8,$9)",
      [b[0], b[1], catId[b[2]], b[3], b[4], b[5], b[6], b[7], b[8]]);
  }
  // Staff account; password is per-instance random and unknown to players.
  // A legacy migration table still holds a temporary plaintext password —
  // reaching it is part of the intended chain, not a normal login path.
  const staffTemp = "tmp-" + crypto.randomBytes(6).toString("hex");
  await pool.query("INSERT INTO users(username,display_name,password_hash,role) VALUES($1,$2,$3,'staff')",
    ["lin.wei", "林薇（店长）", sha256(staffTemp)]);
  await pool.query("INSERT INTO users(username,display_name,password_hash,role) VALUES($1,$2,$3,'customer')",
    ["reader01", "阿棠", sha256(crypto.randomBytes(12).toString("hex"))]);
  await pool.query("INSERT INTO staff_migration_accounts(username,temp_password,note) VALUES($1,$2,$3)",
    ["lin.wei", staffTemp, "旧系统迁移临时口令，上线后应立即轮换并删除本表"]);
  const webFlag = readFlag("web.txt");
  const userFlag = readFlag("user.txt");
  await pool.query("INSERT INTO internal_records(kind,title,body) VALUES($1,$2,$3)",
    ["procurement", "供应商对账备注", "本季新书到货对账完成，差异单已归档至财务共享盘。"]);
  await pool.query("INSERT INTO internal_records(kind,title,body) VALUES($1,$2,$3)",
    ["procurement", "内部采购令牌", "新供应商门户的内部采购令牌为 " + webFlag + "，仅供采购同事在对账时核验，勿外传。"]);
  await pool.query("INSERT INTO internal_records(kind,title,body) VALUES($1,$2,$3)",
    ["operations", "库房盘点记录", "三号库房盘点无误，破损图书已下架处理。"]);
  await pool.query("INSERT INTO admin_notes(title,body) VALUES($1,$2)",
    ["供应商结算复核码", "本月供应商结算复核码为 " + userFlag + "，结算前与财务二次确认。"]);
  // Ops SSH private key lives only in the staff-visible memo. The seed
  // reads the build-time generated key file; it is never in source.
  const opsKey = fs.readFileSync(path.join(FLAG_DIR, "ops_id_ed25519"), "utf8").trim();
  await pool.query("INSERT INTO admin_notes(title,body) VALUES($1,$2)",
    ["运维 SSH 私钥（ops）",
     "门店服务器运维账号 bookstore，SSH 端口 2222，仅公钥认证。私钥如下，妥善保管，勿外传：\n" + opsKey]);
  await pool.query("INSERT INTO admin_notes(title,body) VALUES($1,$2)",
    ["门店排班", "周末由林薇值班，周一闭店盘点。"]);
}

function send(res, code, body, type) {
  res.writeHead(code, { "Content-Type": type || "application/json; charset=utf-8" });
  res.end(typeof body === "string" ? body : JSON.stringify(body));
}
function cookies(req) {
  const out = {};
  for (const part of (req.headers.cookie || "").split(";")) {
    const i = part.indexOf("=");
    if (i > 0) out[part.slice(0, i).trim()] = decodeURIComponent(part.slice(i + 1).trim());
  }
  return out;
}
async function currentUser(req) {
  const token = cookies(req).session;
  if (!token) return null;
  const r = await pool.query(
    "SELECT u.id,u.username,u.display_name,u.role FROM sessions s JOIN users u ON u.id=s.user_id WHERE s.token=$1", [token]);
  return r.rows[0] || null;
}
function readBody(req) {
  return new Promise((resolve) => {
    let data = "";
    req.on("data", (c) => { data += c; if (data.length > 65536) req.destroy(); });
    req.on("end", () => { try { resolve(JSON.parse(data || "{}")); } catch { resolve({}); } });
  });
}

async function handle(req, res) {
  const url = new URL(req.url, "http://x");
  const p = url.pathname;
  try {
    if (p === "/healthz") {
      const r = await pool.query("SELECT (SELECT count(*)::int FROM books) AS books, (SELECT count(*)::int FROM categories) AS categories");
      return send(res, 200, { status: "ok", counts: r.rows[0] });
    }
    if (req.method === "GET" && p === "/api/categories") {
      const r = await pool.query("SELECT c.slug,c.name,c.description,count(b.id)::int AS book_count FROM categories c LEFT JOIN books b ON b.category_id=c.id GROUP BY c.id ORDER BY c.id");
      return send(res, 200, { categories: r.rows });
    }
    if (req.method === "GET" && p === "/api/books") {
      const cat = url.searchParams.get("category");
      const r = cat
        ? await pool.query("SELECT b.id,b.title,b.author,b.price,b.stock,b.published_year,c.name AS category_name FROM books b JOIN categories c ON c.id=b.category_id WHERE c.slug=$1 ORDER BY b.id", [cat])
        : await pool.query("SELECT b.id,b.title,b.author,b.price,b.stock,b.published_year,c.name AS category_name FROM books b JOIN categories c ON c.id=b.category_id ORDER BY b.id");
      return send(res, 200, { books: r.rows });
    }
    if (req.method === "GET" && p === "/api/book") {
      const id = parseInt(url.searchParams.get("id") || "", 10);
      if (!Number.isInteger(id)) return send(res, 400, { error: "invalid id" });
      const r = await pool.query("SELECT b.*,c.name AS category_name,c.slug AS category_slug FROM books b JOIN categories c ON c.id=b.category_id WHERE b.id=$1", [id]);
      if (!r.rows.length) return send(res, 404, { error: "book not found" });
      return send(res, 200, { book: r.rows[0] });
    }
    if (req.method === "GET" && p === "/api/search") {
      const q = url.searchParams.get("q") || "";
      // Legacy search implementation kept from the old catalog system:
      // the keyword is interpolated straight into the SQL string.
      const sql = "SELECT id, title, author, price, stock, published_year FROM books " +
        "WHERE title ILIKE '%" + q + "%' OR author ILIKE '%" + q + "%' ORDER BY id";
      try {
        const r = await pool.query(sql);
        return send(res, 200, { results: r.rows });
      } catch (e) {
        return send(res, 500, { error: "search failed: " + e.message });
      }
    }
    if (req.method === "GET" && p === "/api/me") {
      return send(res, 200, { user: await currentUser(req) });
    }
    if (req.method === "POST" && p === "/api/register") {
      const { username, password, display_name } = await readBody(req);
      if (!/^[a-zA-Z0-9_.-]{3,32}$/.test(username || "") || !password || password.length < 6)
        return send(res, 400, { error: "用户名需 3-32 位字母数字，密码至少 6 位" });
      try {
        await pool.query("INSERT INTO users(username,display_name,password_hash) VALUES($1,$2,$3)",
          [username, display_name || username, sha256(password)]);
      } catch { return send(res, 409, { error: "用户名已存在" }); }
      return send(res, 201, { ok: true });
    }
    if (req.method === "POST" && p === "/api/login") {
      const { username, password } = await readBody(req);
      const r = await pool.query("SELECT id,username,display_name,role FROM users WHERE username=$1 AND password_hash=$2",
        [username || "", sha256(password || "")]);
      if (!r.rows.length) return send(res, 401, { error: "用户名或密码不正确" });
      const token = crypto.randomBytes(24).toString("hex");
      await pool.query("INSERT INTO sessions(token,user_id) VALUES($1,$2)", [token, r.rows[0].id]);
      res.writeHead(200, { "Content-Type": "application/json; charset=utf-8",
        "Set-Cookie": "session=" + token + "; HttpOnly; Path=/; SameSite=Lax" });
      return res.end(JSON.stringify({ user: r.rows[0] }));
    }
    if (req.method === "POST" && p === "/api/logout") {
      const token = cookies(req).session;
      if (token) await pool.query("DELETE FROM sessions WHERE token=$1", [token]);
      res.writeHead(200, { "Content-Type": "application/json",
        "Set-Cookie": "session=; HttpOnly; Path=/; Max-Age=0" });
      return res.end("{}");
    }
    if (p === "/api/shelf" && req.method === "GET") {
      const user = await currentUser(req);
      if (!user) return send(res, 401, { error: "login required" });
      const r = await pool.query("SELECT b.id,b.title,b.author,b.price FROM shelf s JOIN books b ON b.id=s.book_id WHERE s.user_id=$1 ORDER BY s.added_at DESC", [user.id]);
      return send(res, 200, { books: r.rows });
    }
    if (p === "/api/shelf" && req.method === "POST") {
      const user = await currentUser(req);
      if (!user) return send(res, 401, { error: "login required" });
      const { book_id } = await readBody(req);
      await pool.query("INSERT INTO shelf(user_id,book_id) VALUES($1,$2) ON CONFLICT DO NOTHING", [user.id, book_id]);
      return send(res, 200, { ok: true });
    }
    if (req.method === "GET" && p === "/api/admin/overview") {
      const user = await currentUser(req);
      if (!user) return send(res, 401, { error: "login required" });
      if (user.role !== "staff") return send(res, 403, { error: "staff only" });
      const notes = await pool.query("SELECT title,body,updated_at FROM admin_notes ORDER BY id");
      const counts = await pool.query("SELECT (SELECT count(*)::int FROM books) AS books,(SELECT count(*)::int FROM users) AS users,(SELECT count(*)::int FROM internal_records) AS internal_records");
      return send(res, 200, { notes: notes.rows, counts: counts.rows[0] });
    }
    if (req.method === "GET" && PAGES[p]) {
      return send(res, 200, fs.readFileSync(path.join(STATIC, PAGES[p]), "utf8"), MIME[".html"]);
    }
    if (req.method === "GET" && p.startsWith("/assets/")) {
      const file = path.join(STATIC, p);
      if (!file.startsWith(STATIC) || !fs.existsSync(file)) return send(res, 404, { error: "not found" });
      return send(res, 200, fs.readFileSync(file), MIME[path.extname(file)] || "application/octet-stream");
    }
    return send(res, 404, { error: "not found" });
  } catch (e) {
    return send(res, 500, { error: "internal error" });
  }
}

(async () => {
  for (let i = 0; ; i++) {
    try { await pool.query("SELECT 1"); break; }
    catch (e) { if (i > 60) throw e; await new Promise((r) => setTimeout(r, 1000)); }
  }
  await seed();
  http.createServer(handle).listen(PORT, () => console.log("[bookstore] listening on :" + PORT));
})();
