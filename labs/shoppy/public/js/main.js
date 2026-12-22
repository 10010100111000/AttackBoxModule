(function () {
  const preloader = document.querySelector('.preloader');
  const scene = document.getElementById('scene');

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
        const moveX = x * depth * 42;
        const moveY = y * depth * 26;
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
