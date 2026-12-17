// 栖云帮助中心前端公共逻辑。服务端数据一律用 textContent 渲染；
// 三处历史遗留的 innerHTML 渲染（搜索关键词、最近搜索、嵌入卡片）
// 是本训练靶机的 DOM XSS 考核点，见 Lab README 的来源说明。
let ME = null;
let CSRF = null;

async function api(path, options = {}) {
  const headers = Object.assign({"Content-Type": "application/json"}, options.headers || {});
  if (CSRF && (options.method || "GET") !== "GET") headers["X-CSRF-Token"] = CSRF;
  const res = await fetch(path, Object.assign({}, options, {headers}));
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.error || ("请求失败（" + res.status + "）"));
  return data;
}

function el(tag, text, className) {
  const node = document.createElement(tag);
  if (text !== undefined && text !== null) node.textContent = text;
  if (className) node.className = className;
  return node;
}

function fmtTime(ts) {
  if (!ts) return "—";
  return new Date(ts * 1000).toLocaleString("zh-CN", {hour12: false});
}

const STATUS_TEXT = {open: "待处理", pending: "处理中", resolved: "已解决",
                     closed: "已关闭", completed: "已审阅", rejected: "已退回"};

async function initChrome() {
  const data = await api("/api/me").catch(() => ({user: null}));
  ME = data.user; CSRF = data.csrf || null;
  const box = document.getElementById("userbox");
  if (!box) return;
  box.textContent = "";
  if (ME) {
    box.append(el("span", ME.display_name + "（" + ME.username + "） "));
    if (ME.role === "admin") {
      const a = el("a", "管理后台"); a.href = "/admin"; box.append(a, el("span", " · "));
    }
    const out = el("a", "退出"); out.href = "#";
    out.addEventListener("click", async (e) => {
      e.preventDefault();
      await api("/api/logout", {method: "POST", body: "{}"}).catch(() => {});
      location.href = "/";
    });
    box.append(out);
  } else {
    const login = el("a", "登录"); login.href = "/login";
    const reg = el("a", "注册"); reg.href = "/register";
    box.append(login, el("span", " · "), reg);
  }
}

function requireLogin() {
  if (!ME) { location.href = "/login?next=" + encodeURIComponent(location.pathname); return false; }
  return true;
}

function showError(id, message) {
  const node = document.getElementById(id);
  if (node) { node.textContent = message; node.style.display = "block"; }
}
function showNotice(id, message) {
  const node = document.getElementById(id);
  if (node) { node.textContent = message; node.style.display = "block"; }
}

// ---- 最近搜索（localStorage）-------------------------------------------
// 历史实现：把最近搜索词拼成 HTML 后用 innerHTML 渲染，
// 以便在搜索词中保留 <b> 等强调标记。存储数据未经净化即进入 sink。
const RECENT_KEY = "qiyun_recent_searches";

function rememberSearch(term) {
  if (!term) return;
  let list = [];
  try { list = JSON.parse(localStorage.getItem(RECENT_KEY) || "[]"); } catch (e) { list = []; }
  list = [term].concat(list.filter((t) => t !== term)).slice(0, 6);
  localStorage.setItem(RECENT_KEY, JSON.stringify(list));
}

function renderRecentSearches(container) {
  if (!container) return;
  let list = [];
  try { list = JSON.parse(localStorage.getItem(RECENT_KEY) || "[]"); } catch (e) { list = []; }
  container.textContent = "";
  if (!list.length) return;
  container.append(el("span", "最近搜索：", "meta"));
  for (const term of list) {
    const chip = el("span", null, "chip");
    chip.innerHTML = term;  // DOM sink: localStorage -> innerHTML
    chip.addEventListener("click", () => {
      location.href = "/search#q=" + encodeURIComponent(term);
    });
    container.append(chip);
  }
}
