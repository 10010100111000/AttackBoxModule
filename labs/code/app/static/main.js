(function () {
  "use strict";
  var textarea = document.getElementById("source");
  var output = document.getElementById("output");
  var status = document.getElementById("status");
  if (!textarea) return;
  var editor = (window.CodeMirror && window.CodeMirror.fromTextArea)
    ? window.CodeMirror.fromTextArea(textarea, {
        lineNumbers: true, mode: "python", theme: "dracula",
        indentUnit: 4, tabSize: 4, lineWrapping: false
      })
    : null;
  var getCode = function () { return editor ? editor.getValue() : textarea.value; };
  var run = document.getElementById("run");
  var save = document.getElementById("save");
  var dialog = document.getElementById("save-dialog");
  var form = document.getElementById("save-form");
  var search = new URLSearchParams(window.location.search);
  var codeId = search.get("code_id");

  run.addEventListener("click", async function () {
    run.disabled = true;
    output.textContent = "Running...";
    status.textContent = "Executing";
    try {
      var response = await fetch("/run_code", {
        method: "POST", headers: {"Content-Type": "application/x-www-form-urlencoded"},
        body: new URLSearchParams({code: getCode()})
      });
      var data = await response.json();
      output.textContent = data.output || data.error || "(no printed output)";
      status.textContent = response.ok ? "Finished" : "Failed";
    } catch (error) {
      output.textContent = "Connection error: " + error.message;
      status.textContent = "Failed";
    } finally {
      run.disabled = false;
    }
  });

  save.addEventListener("click", function () {
    if (dialog.showModal) dialog.showModal();
    else dialog.setAttribute("open", "");
    document.getElementById("snippet-name").focus();
  });
  document.getElementById("cancel-save").addEventListener("click", function () {
    if (dialog.close) dialog.close();
    else dialog.removeAttribute("open");
  });
  form.addEventListener("submit", async function (event) {
    event.preventDefault();
    var values = {name: document.getElementById("snippet-name").value, code: getCode()};
    if (codeId) values.code_id = codeId;
    try {
      var response = await fetch("/save_code", {
        method: "POST", headers: {"Content-Type": "application/x-www-form-urlencoded"},
        body: new URLSearchParams(values)
      });
      var data = await response.json();
      if (!response.ok) { status.textContent = data.error || "Could not save."; return; }
      codeId = data.code_id;
      history.replaceState(null, "", "/?code_id=" + encodeURIComponent(codeId));
      status.textContent = "Saved: " + data.name;
      if (dialog.close) dialog.close(); else dialog.removeAttribute("open");
    } catch (error) {
      status.textContent = "Unable to save: " + error.message;
    }
  });
})();
