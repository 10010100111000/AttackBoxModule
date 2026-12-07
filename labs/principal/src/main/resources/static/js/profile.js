(async function () {
  const form = document.querySelector("#profile-form");
  if (!form) return;
  const notice = document.querySelector("#profile-notice");
  try {
    await Principal.requireSession();
    const data = await Principal.api("/api/profile");
    form.elements.displayName.value = data.display_name;
    document.querySelector("#profile-username").textContent = data.username;
    document.querySelector("#profile-email").textContent = data.email;
    document.querySelector("#profile-department").textContent = data.department;
    document.querySelector("#profile-title").textContent = data.title;
  } catch (error) {
    if (error.status !== 401) Principal.notice(notice, error.message, "error");
  }
  form.addEventListener("submit", async function (event) {
    event.preventDefault();
    try {
      const result = await Principal.api("/api/profile", {
        method: "PUT",
        body: JSON.stringify({ displayName: form.elements.displayName.value })
      });
      form.elements.displayName.value = result.display_name;
      Principal.notice(notice, "Your profile has been updated.");
    } catch (error) { Principal.notice(notice, error.message, "error"); }
  });
})();
