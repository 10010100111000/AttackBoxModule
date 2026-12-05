'use strict';

(() => {
  const code = document.getElementById('code');
  const output = document.getElementById('output');
  const runButton = document.getElementById('run-button');
  const clearButton = document.getElementById('clear-button');
  const status = document.getElementById('run-status');
  if (!code || !output || !runButton || !clearButton || !status) return;

  runButton.addEventListener('click', async () => {
    runButton.disabled = true;
    status.textContent = 'Running…';
    output.textContent = 'Executing your program…';
    try {
      const response = await fetch('/run', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ code: code.value })
      });
      const data = await response.json();
      const lines = [];
      if (data.stdout) lines.push(data.stdout);
      if (data.result) lines.push('=> ' + data.result);
      if (data.error) lines.push('Error: ' + data.error);
      output.textContent = lines.join('\n') || '(no output)';
      status.textContent = data.ok ? 'Finished' : 'Program returned an error';
    } catch (error) {
      output.textContent = 'Request failed: ' + error.message;
      status.textContent = 'Request failed';
    } finally {
      runButton.disabled = false;
    }
  });

  clearButton.addEventListener('click', () => {
    output.textContent = '';
    status.textContent = 'Ready to run';
  });
})();
