(() => {
  const backToTop = document.querySelector(".back-to-top");
  if (!backToTop) return;

  const toggleBackToTop = () => {
    if (window.scrollY > 100) backToTop.classList.add("active");
    else backToTop.classList.remove("active");
  };

  window.addEventListener("scroll", toggleBackToTop, { passive: true });
  backToTop.addEventListener("click", (event) => {
    event.preventDefault();
    window.scrollTo({ top: 0, behavior: "smooth" });
  });
  toggleBackToTop();
})();
