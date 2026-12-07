(async function () {
  try {
    const data = await Principal.requireSession();
    document.querySelector("#welcome-name").textContent = data.user.displayName;
    document.querySelector("#welcome-role").textContent = data.user.role.replace("ROLE_", "");
    document.querySelector("#welcome-department").textContent = data.user.department;
    document.querySelector("#metric-employees").textContent = data.metrics.employees;
    document.querySelector("#metric-reviews").textContent = data.metrics.openReviews;
    document.querySelector("#metric-announcements").textContent = data.metrics.announcements;
    if (!data.capabilities.directory) document.querySelector("#directory-card").hidden = true;
    if (!data.capabilities.settings) document.querySelector("#settings-card").hidden = true;
  } catch (error) {
    if (error.status !== 401) Principal.notice("#dashboard-notice", error.message, "error");
  }
})();
