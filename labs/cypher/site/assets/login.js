(function () {
  const form = document.getElementById('login-form');
  const button = document.getElementById('login-submit');
  const error = document.getElementById('login-error');

  form.addEventListener('submit', async function (event) {
    event.preventDefault();
    error.textContent = '';
    button.disabled = true;
    button.textContent = 'Signing in…';
    try {
      const response = await fetch('/api/auth', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          username: document.getElementById('username').value,
          password: document.getElementById('password').value
        })
      });
      const result = await response.json();
      if (!response.ok) throw new Error(result.detail || 'Unable to sign in');
      window.location.href = result.redirect || '/demo';
    } catch (err) {
      error.textContent = err.message;
      button.disabled = false;
      button.innerHTML = 'Sign in <span>→</span>';
    }
  });
})();
