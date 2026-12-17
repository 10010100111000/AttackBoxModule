// Northgate Books前端公共逻辑。服务端数据用 textContent/转义渲染。
async function api(path, options = {}) {
  const res = await fetch(path, Object.assign(
    { headers: { "Content-Type": "application/json" } }, options));
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.error || ("请求失败（" + res.status + "）"));
  return data;
}
function esc(s) {
  return String(s ?? "").replace(/[&<>"']/g, (c) =>
    ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}
function bookRow(b) {
  return `<a class="list-group-item list-group-item-action d-flex justify-content-between align-items-center"
    href="/book?id=${encodeURIComponent(b.id)}"><span><strong>${esc(b.title)}</strong>
    <span class="text-muted small"> ${esc(b.author)} · ${esc(b.published_year ?? "")}</span></span>
    <span class="text-primary">¥${esc(b.price)}</span></a>`;
}
async function initChrome() {
  const box = document.getElementById("userbox");
  if (!box) return;
  const { user } = await api("/api/me").catch(() => ({ user: null }));
  if (!user) {
    box.innerHTML = '<a class="text-white" href="/login">登录</a> · <a class="text-white" href="/register">注册</a>';
    return;
  }
  box.innerHTML = `<span class="dropdown"><a class="text-white dropdown-toggle" href="#" data-bs-toggle="dropdown">${esc(user.display_name)}</a>
    <ul class="dropdown-menu dropdown-menu-end">
    <li><a class="dropdown-item" href="/account">账号中心</a></li>
    <li><a class="dropdown-item" href="/shelf">我的书架</a></li>
    ${user.role === "staff" ? '<li><a class="dropdown-item" href="/admin">店员后台</a></li>' : ""}
    <li><hr class="dropdown-divider"></li>
    <li><a class="dropdown-item" href="#" id="logout">退出</a></li></ul></span>`;
  document.getElementById("logout").addEventListener("click", async (e) => {
    e.preventDefault();
    await api("/api/logout", { method: "POST", body: "{}" }).catch(() => {});
    location.href = "/";
  });
}
