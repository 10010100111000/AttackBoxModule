(function () {
  const TOKEN_KEY = "principal_access_token";
  const USER_KEY = "principal_username";

  async function api(path, options) {
    const opts = options || {};
    const headers = new Headers(opts.headers || {});
    const token = localStorage.getItem(TOKEN_KEY);
    if (token) headers.set("Authorization", "Bearer " + token);
    if (opts.body && !headers.has("Content-Type")) headers.set("Content-Type", "application/json");
    const response = await fetch(path, Object.assign({}, opts, { headers }));
    const raw = await response.text();
    let data = {};
    if (raw) {
      try { data = JSON.parse(raw); } catch (_) { data = { message: raw }; }
    }
    if (!response.ok) {
      const error = new Error(data.error || data.message || ("Request failed: " + response.status));
      error.status = response.status;
      throw error;
    }
    return data;
  }

  function notice(target, message, kind) {
    const element = typeof target === "string" ? document.querySelector(target) : target;
    if (!element) return;
    element.textContent = message;
    element.className = "notice" + (kind ? " " + kind : "");
    element.hidden = false;
  }

  function clearNotice(target) {
    const element = typeof target === "string" ? document.querySelector(target) : target;
    if (element) element.hidden = true;
  }

  function logout() {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(USER_KEY);
    window.location.assign("/login");
  }

  async function requireSession() {
    try { return await api("/api/dashboard"); }
    catch (error) { if (error.status === 401) logout(); throw error; }
  }

  document.addEventListener("click", function (event) {
    const button = event.target.closest("[data-logout]");
    if (button) { event.preventDefault(); logout(); }
  });

  document.addEventListener("DOMContentLoaded", function () {
    const name = localStorage.getItem(USER_KEY);
    document.querySelectorAll("[data-session-name]").forEach(function (node) {
      node.textContent = name || "Signed in";
    });
  });

  window.Principal = { api, notice, clearNotice, logout, requireSession };
})();
