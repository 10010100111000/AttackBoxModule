document.addEventListener("DOMContentLoaded", function () {
    const editor = document.getElementById("codeEditor");
    const output = document.getElementById("outputContainer");
    const runButton = document.getElementById("runButton");
    const saveButton = document.getElementById("saveButton");

    // The same script is loaded on the public landing page and dashboard.
    // Bind editor controls only when the dashboard actually provides them.
    if (runButton && editor && output) {
        runButton.addEventListener("click", () => {
            const code = editor.value;
            if (!code.trim()) {
                output.textContent = "Please enter some JavaScript code to run.";
                return;
            }
            fetch("/run_code", {
                method: "POST",
                headers: {"Content-Type": "application/json"},
                body: JSON.stringify({code})
            })
            .then(async response => {
                const data = await response.json();
                if (!response.ok && !data.error) throw new Error("Request failed");
                return data;
            })
            .then(data => {
                if (Object.prototype.hasOwnProperty.call(data, "result")) {
                    output.textContent = data.result === null ? "null" : String(data.result);
                } else if (data.error) {
                    output.textContent = `Error: ${data.error}`;
                }
            })
            .catch(error => {
                output.textContent = `An error occurred: ${error.message}`;
            });
        });
    }

    document.querySelectorAll(".code-link").forEach(link => {
        link.addEventListener("click", event => {
            event.preventDefault();
            if (!editor) return;
            editor.value = link.getAttribute("data-code") || "";
            editor.focus();
        });
    });

    if (saveButton && editor) {
        saveButton.addEventListener("click", () => {
            const code = editor.value;
            if (!code.trim()) {
                alert("Please enter some code to save.");
                return;
            }
            fetch("/save_code", {
                method: "POST",
                headers: {"Content-Type": "application/json"},
                body: JSON.stringify({code})
            })
            .then(response => response.json())
            .then(data => {
                if (data.message) {
                    alert(data.message);
                    location.reload();
                } else if (data.error) {
                    alert(`Error: ${data.error}`);
                }
            })
            .catch(error => alert(`An error occurred: ${error.message}`));
        });
    }

    document.querySelectorAll(".delete-code-btn").forEach(button => {
        button.addEventListener("click", event => {
            event.preventDefault();
            const codeId = button.getAttribute("data-code-id");
            if (!confirm("Are you sure you want to delete this code?")) return;
            fetch(`/delete_code/${codeId}`, {
                method: "POST",
                headers: {"Content-Type": "application/json"}
            })
            .then(response => response.json())
            .then(data => {
                if (data.message) {
                    alert(data.message);
                    location.reload();
                } else if (data.error) {
                    alert(`Error: ${data.error}`);
                }
            })
            .catch(error => alert(`An error occurred: ${error.message}`));
        });
    });
});
