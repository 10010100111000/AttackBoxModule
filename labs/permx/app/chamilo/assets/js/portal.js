document.addEventListener("DOMContentLoaded", () => {
  const path = window.location.pathname;
  document.querySelectorAll(".site-nav a").forEach((link) => {
    const href = link.getAttribute("href") || "";
    if (href === path || (path === "/" && href === "/index.php")) {
      link.setAttribute("aria-current", "page");
    }
  });

  document.querySelectorAll(".flash").forEach((flash) => {
    flash.addEventListener("click", () => flash.remove());
  });
});
