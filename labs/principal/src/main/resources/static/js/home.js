(async function () {
  const target = document.querySelector("#announcement-list");
  if (!target) return;
  try {
    const data = await Principal.api("/api/announcements");
    target.replaceChildren();
    data.forEach(function (item) {
      const article = document.createElement("article");
      article.className = "panel";
      const title = document.createElement("h3");
      title.textContent = item.title;
      const body = document.createElement("p");
      body.textContent = item.body;
      const date = document.createElement("span");
      date.className = "small muted";
      date.textContent = String(item.published_on || "");
      article.append(title, body, date);
      target.append(article);
    });
    if (!data.length) target.textContent = "There are no current announcements.";
  } catch (_) { target.textContent = "Announcements are temporarily unavailable."; }
})();
