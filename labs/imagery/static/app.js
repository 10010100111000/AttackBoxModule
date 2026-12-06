let currentUser = null;
let activeCollection = "All";
let transformImageId = null;
const $ = (selector) => document.querySelector(selector);
const showNotice = (message, error = false) => {
  const notice = $("#notice");
  notice.textContent = message;
  notice.classList.remove("hidden", "error");
  if (error) notice.classList.add("error");
  window.setTimeout(() => notice.classList.add("hidden"), 5000);
};
const escapeHtml = (value) => String(value ?? "").replace(/[&<>"']/g, (character) => ({
  "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
}[character]));
async function api(path, options = {}) {
  const response = await fetch(path, {
    credentials: "same-origin",
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.message || ("Request failed: " + response.status));
  return data;
}
async function checkAuthStatus() {
  const data = await api("/auth_status");
  currentUser = data.loggedIn ? data : null;
  updateUIBasedOnAuth();
  return data;
}
function updateUIBasedOnAuth() {
  const loggedIn = Boolean(currentUser);
  $("#loginNav").classList.toggle("hidden", loggedIn);
  $("#registerNav").classList.toggle("hidden", loggedIn);
  $("#logoutNav").classList.toggle("hidden", !loggedIn);
  $("#reportNav").classList.toggle("hidden", !loggedIn);
  $("#adminNav").classList.toggle("hidden", !currentUser?.isAdmin);
  $("#accountName").textContent = currentUser?.username || "";
}
async function navigateTo(pageId) {
  let target = pageId;
  const auth = await checkAuthStatus();
  if (["gallery", "upload", "reportBug"].includes(target) && !auth.loggedIn) {
    showNotice("Please sign in to access your gallery.", true);
    target = "login";
  }
  if (target === "adminPanel" && !auth.isAdmin) {
    showNotice("Administrator access is required.", true);
    target = "login";
  }
  document.querySelectorAll(".page-content").forEach((page) => page.classList.add("hidden"));
  const page = document.getElementById(target + "Page");
  if (page) page.classList.remove("hidden");
  if (target === "gallery") await loadGalleryImages();
  if (target === "adminPanel") await loadAdminPanelContent();
  if (target === "upload") $("#uploadForm").reset();
  window.location.hash = target === "home" ? "" : target;
}
window.navigateTo = navigateTo;
async function logout() {
  try {
    await api("/logout", { method: "POST", body: "{}" });
    currentUser = null;
    updateUIBasedOnAuth();
    showNotice("You have signed out.");
    navigateTo("home");
  } catch (error) { showNotice(error.message, true); }
}
window.logout = logout;
$("#loginForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  const form = new FormData(event.currentTarget);
  try {
    const data = await api("/login", { method: "POST", body: JSON.stringify(Object.fromEntries(form)) });
    currentUser = { loggedIn: true, ...data.user };
    updateUIBasedOnAuth();
    showNotice(data.message);
    navigateTo("gallery");
  } catch (error) { showNotice(error.message, true); }
});
$("#registerForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  const form = new FormData(event.currentTarget);
  try {
    const data = await api("/register", { method: "POST", body: JSON.stringify(Object.fromEntries(form)) });
    showNotice(data.message);
    navigateTo("login");
  } catch (error) { showNotice(error.message, true); }
});
$("#uploadForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  const uploadForm = event.currentTarget;
  const form = new FormData(uploadForm);
  try {
    const response = await fetch("/upload_image", { method: "POST", body: form, credentials: "same-origin" });
    const data = await response.json();
    if (!response.ok) throw new Error(data.message || "Upload failed.");
    showNotice("Image uploaded successfully.");
    uploadForm.reset();
    navigateTo("gallery");
  } catch (error) { showNotice(error.message, true); }
});
$("#bugForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  const bugForm = event.currentTarget;
  const form = new FormData(bugForm);
  try {
    const data = await api("/report_bug", { method: "POST", body: JSON.stringify(Object.fromEntries(form)) });
    showNotice(data.message);
    bugForm.reset();
  } catch (error) { showNotice(error.message, true); }
});
async function loadGalleryImages() {
  try {
    const data = await api("/images");
    const images = data.images || [];
    const groups = ["All", ...new Set(images.map((image) => image.group || "Unsorted"))];
    $("#collectionFilters").innerHTML = groups.map((group) =>
      '<button class="filter-chip ' + (activeCollection === group ? "active" : "") +
      '" onclick="setCollection(' + escapeHtml(JSON.stringify(group)) + ')">' + escapeHtml(group) + "</button>"
    ).join("");
    const visible = activeCollection === "All" ? images : images.filter((image) => image.group === activeCollection);
    $("#galleryGrid").innerHTML = visible.map((image) => {
      const transformButton = currentUser?.isTestuser
        ? '<button onclick="openTransform(' + escapeHtml(JSON.stringify(image.id)) + ')">Transform</button>' : "";
      return '<article class="image-card"><img src="' + escapeHtml(image.url) + '" alt="' + escapeHtml(image.title) + '">' +
        '<div class="image-info"><strong>' + escapeHtml(image.title) + '</strong><p>' +
        escapeHtml(image.group) + ' · ' + escapeHtml(image.uploadedBy) + '</p></div><div class="image-actions">' +
        transformButton + '<button onclick="deleteImage(' + escapeHtml(JSON.stringify(image.id)) + ')">Delete</button></div></article>';
    }).join("");
    $("#emptyGallery").classList.toggle("hidden", visible.length > 0);
    $("#galleryGrid").classList.toggle("hidden", visible.length === 0);
  } catch (error) { showNotice(error.message, true); }
}
window.setCollection = (group) => { activeCollection = group; loadGalleryImages(); };
async function deleteImage(imageId) {
  if (!window.confirm("Delete this image from your gallery?")) return;
  try {
    const data = await api("/delete_image", { method: "POST", body: JSON.stringify({ imageId }) });
    showNotice(data.message);
    loadGalleryImages();
  } catch (error) { showNotice(error.message, true); }
}
window.deleteImage = deleteImage;
function openTransform(imageId) {
  transformImageId = imageId;
  $("#transformModal").classList.remove("hidden");
}
window.openTransform = openTransform;
function closeTransform() { $("#transformModal").classList.add("hidden"); }
window.closeTransform = closeTransform;
$("#transformType").addEventListener("change", () => {
  const type = $("#transformType").value;
  $("#cropFields").classList.toggle("hidden", type !== "crop");
  $("#degreesField").classList.toggle("hidden", type !== "rotate");
  $("#valueField").classList.toggle("hidden", !["saturation", "brightness", "contrast"].includes(type));
});
$("#transformForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  const form = new FormData(event.currentTarget);
  const type = form.get("transformType");
  const params = {};
  for (const [key, value] of form.entries()) if (key !== "transformType") params[key] = value;
  try {
    const data = await api("/apply_visual_transform", { method: "POST", body: JSON.stringify({ imageId: transformImageId, transformType: type, params }) });
    showNotice(data.message);
    closeTransform();
    loadGalleryImages();
  } catch (error) { showNotice(error.message, true); }
});
async function loadAdminPanelContent() {
  try {
    const [users, reports] = await Promise.all([api("/admin/users"), api("/admin/bug_reports")]);
    $("#memberCount").textContent = users.users.length;
    $("#reportCount").textContent = reports.bug_reports.length;
    $("#usersList").innerHTML = users.users.map((user) =>
      '<div class="user-row"><strong>' + escapeHtml(user.username) + '</strong><small>ID ' +
      escapeHtml(user.displayId) + (user.isAdmin ? " · Administrator" : "") +
      (user.isTestuser ? " · Test account" : "") + "</small></div>"
    ).join("");
    $("#noBugReports").classList.toggle("hidden", reports.bug_reports.length > 0);
    $("#bugReportsList").innerHTML = "";
    reports.bug_reports.forEach((report) => {
      const card = document.createElement("article");
      card.className = "report-card";
      // This field is deliberately not escaped, matching the stored-XSS flaw in the original admin view.
      card.innerHTML = '<small>Report ID: ' + escapeHtml(report.id) + '</small><small>Submitted by: ' +
        escapeHtml(report.reporter) + ' · ' + new Date(report.timestamp).toLocaleString() +
        '</small><h3>' + escapeHtml(report.name) + '</h3><div class="report-details">' +
        report.details + '</div><button onclick="deleteBugReport(' + JSON.stringify(report.id) + ')">Delete report</button>';
      $("#bugReportsList").appendChild(card);
    });
  } catch (error) { showNotice(error.message, true); }
}
window.loadAdminPanelContent = loadAdminPanelContent;
async function deleteBugReport(reportId) {
  try {
    const data = await api("/admin/delete_bug_report", { method: "POST", body: JSON.stringify({ reportId }) });
    showNotice(data.message);
    loadAdminPanelContent();
  } catch (error) { showNotice(error.message, true); }
}
window.deleteBugReport = deleteBugReport;
document.addEventListener("DOMContentLoaded", async () => {
  try {
    await checkAuthStatus();
    const routePages = {
      "/login": "login",
      "/register": "register",
      "/gallery": "gallery",
      "/upload": "upload",
      "/report_bug": "reportBug",
      "/admin": "adminPanel",
      "/about": "home"
    };
    const requested = window.location.hash.replace("#", "") || routePages[window.location.pathname] || "home";
    if (requested === "adminPanel" && !currentUser?.isAdmin) navigateTo("login");
    else navigateTo(requested);
  } catch (_) { navigateTo("home"); }
});
