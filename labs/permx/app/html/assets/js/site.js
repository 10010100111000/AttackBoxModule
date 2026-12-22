document.addEventListener("DOMContentLoaded", () => {
  const toggle = document.querySelector(".nav-toggle");
  const nav = document.querySelector(".nav");
  if (toggle && nav) {
    toggle.addEventListener("click", () => {
      const open = nav.classList.toggle("open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
    });
  }
  document.querySelectorAll(".form-stack").forEach((form) => {
    form.addEventListener("submit", (event) => {
      event.preventDefault();
      const note = form.parentElement.querySelector(".form-note");
      if (note) {
        note.textContent = "This website does not send messages. Please contact us by email.";
      }
    });
  });
});
