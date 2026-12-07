(function () {
  const keyStatus = document.querySelector("#identity-key-status");
  if (keyStatus) {
    fetch("/api/auth/jwks")
      .then(function (response) {
        if (!response.ok) throw new Error("Key metadata unavailable");
        return response.json();
      })
      .then(function (data) {
        const key = (data.keys || [])[0];
        keyStatus.textContent = key
          ? "Identity encryption key: " + key.kid + " (" + key.alg + ")"
          : "Identity key metadata is unavailable.";
      })
      .catch(function () {
        keyStatus.textContent = "Identity key metadata is temporarily unavailable.";
      });
  }

  const form = document.querySelector("#login-form");
  if (!form) return;
  form.addEventListener("submit", async function (event) {
    event.preventDefault();
    Principal.clearNotice("#login-notice");
    const submit = form.querySelector("button[type=submit]");
    submit.disabled = true;
    submit.textContent = "Signing in...";
    try {
      const username = form.elements.username.value.trim();
      const password = form.elements.password.value;
      const result = await Principal.api("/api/auth/login", {
        method: "POST",
        body: JSON.stringify({ username, password })
      });
      localStorage.setItem("principal_access_token", result.token);
      localStorage.setItem("principal_username", result.user.username);
      window.location.assign("/dashboard");
    } catch (error) {
      Principal.notice("#login-notice", error.message || "Sign-in failed.", "error");
    } finally {
      submit.disabled = false;
      submit.textContent = "Sign in";
    }
  });
})();
