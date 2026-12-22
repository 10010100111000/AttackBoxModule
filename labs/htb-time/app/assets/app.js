(() => {
  const form = document.getElementById("parser-form");
  const mode = document.getElementById("mode");
  const input = document.getElementById("json-input");
  const output = document.getElementById("json-output");
  const state = document.getElementById("result-state");
  const process = document.getElementById("process");

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    process.disabled = true;
    process.textContent = "PROCESSING...";
    state.textContent = "";

    try {
      const response = await fetch("/", {
        method: "POST",
        headers: { "Content-Type": "application/x-www-form-urlencoded" },
        body: new URLSearchParams({ data: input.value, mode: mode.value })
      });
      const payload = await response.json();

      if (mode.value === "1") {
        output.value = payload.formatted ?? "null";
      } else {
        output.value = payload.message || "Validator returned no result.";
      }

      state.textContent = payload.ok ? "Done." : "Validation returned an error.";
      state.dataset.kind = payload.ok ? "success" : "error";
    } catch (error) {
      output.value = "The request could not be completed.";
      state.textContent = "Request failed.";
      state.dataset.kind = "error";
    } finally {
      process.disabled = false;
      process.textContent = "PROCESS";
    }
  });
})();
