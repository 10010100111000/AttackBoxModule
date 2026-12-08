(async function () {
  const table = document.querySelector("#users-table tbody");
  const search = document.querySelector("#user-search");
  const notice = document.querySelector("#users-notice");
  if (!table || !search) return;
  function cell(value) {
    const td = document.createElement("td");
    td.textContent = value == null ? "" : String(value);
    return td;
  }
  async function load() {
    Principal.clearNotice(notice);
    try {
      const result = await Principal.api("/api/users?q=" + encodeURIComponent(search.value));
      table.replaceChildren();
      result.users.forEach(function (user) {
        const row = document.createElement("tr");
        row.append(
          cell(user.display_name), cell(user.username), cell(user.department),
          cell(user.role), cell(user.title), cell(user.location), cell(user.note)
        );
        table.append(row);
      });
      if (!result.users.length) Principal.notice(notice, "No employees match this search.");
      document.querySelector("#users-count").textContent = result.count + " records";
    } catch (error) {
      if (error.status === 401) return;
      Principal.notice(notice, error.status === 403 ? "Your account does not have directory access." : error.message, "error");
    }
  }
  search.addEventListener("input", load);
  await load();
})();
