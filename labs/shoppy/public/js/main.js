/*
 * Source selection record:
 * - The archived Shoppy wait-page HTML is documented in 7RU7H/CTFs
 *   (commit dc835283b6e68fb380c3831f986baee50e6ab88a; repository GPL-3.0).
 * - A separate CTF mirror containing the original JS bundle has no declared
 *   repository license, so its scripts are not copied into this Lab.
 * - This local script independently reproduces the observed preloader,
 *   2030-10-31 countdown, and pointer-driven parallax behavior.
 */
(function () {
  const preloader = document.querySelector('.preloader');
  const scene = document.getElementById('scene');
  const countdown = document.getElementById('countdown');

  function hidePreloader() {
    if (preloader) preloader.classList.add('is-hidden');
  }

  if (document.readyState === 'complete') {
    window.setTimeout(hidePreloader, 250);
  } else {
    window.addEventListener('load', function () {
      window.setTimeout(hidePreloader, 250);
    }, { once: true });
  }

  if (countdown) {
    // The original Shoppy countdown targets 31 October 2030.
    const deadline = new Date(2030, 9, 31, 0, 0, 0).getTime();
    const daySeconds = 24 * 60 * 60;
    const yearSeconds = 365.25 * daySeconds;

    function pad(value) {
      return String(value).padStart(2, '0');
    }

    function updateCountdown() {
      let remaining = Math.max(0, Math.floor((deadline - Date.now()) / 1000));
      const years = Math.floor(remaining / yearSeconds);
      remaining -= Math.floor(years * yearSeconds);
      const days = Math.floor(remaining / daySeconds);
      remaining -= days * daySeconds;
      const hours = Math.floor(remaining / 3600);
      remaining -= hours * 3600;
      const minutes = Math.floor(remaining / 60);
      const seconds = remaining - minutes * 60;

      countdown.innerHTML = [
        [pad(days), 'days'],
        [pad(hours), 'hrs'],
        [pad(minutes), 'min'],
        [pad(seconds), 'sec'],
      ].map(([value, label]) =>
        '<div class="time-part"><span>' + value + '</span><span class="time-label">' + label + '</span></div>'
      ).join('');
    }

    updateCountdown();
    window.setInterval(updateCountdown, 1000);
  }

  if (!scene || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;

  const layers = Array.from(scene.querySelectorAll('.layer[data-depth]'));
  let frame = 0;

  function moveScene(event) {
    const rect = scene.getBoundingClientRect();
    const x = (event.clientX - rect.left) / rect.width - 0.5;
    const y = (event.clientY - rect.top) / rect.height - 0.5;
    if (frame) window.cancelAnimationFrame(frame);
    frame = window.requestAnimationFrame(function () {
      layers.forEach(function (layer) {
        const depth = Number(layer.dataset.depth || 0);
        const moveX = x * depth * 25;
        const moveY = y * depth * 15;
        layer.style.transform = 'translate3d(' + moveX + 'px,' + moveY + 'px,0)';
      });
      frame = 0;
    });
  }

  scene.addEventListener('pointermove', moveScene);
  scene.addEventListener('pointerleave', function () {
    layers.forEach(function (layer) { layer.style.transform = ''; });
  });
})();
