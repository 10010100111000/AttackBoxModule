(function () {
  const presets = {
    all: 'MATCH (n) RETURN n',
    dns: 'MATCH (n:DNS_NAME) RETURN n',
    ip: 'MATCH (n:IP_ADDRESS) RETURN n',
    http: 'MATCH (n:DNS_NAME) WHERE n.scope_distance = 0 CALL custom.getUrlStatusCode(n.data) YIELD statusCode RETURN n.data, statusCode',
    txt: 'MATCH (n1)-[:TXT]->(n2) RETURN n1,n2',
    mx: 'MATCH (n1)-[:MX]->(n2) RETURN n1,n2',
    ns: 'MATCH (n1)-[:NS]->(n2) RETURN n1,n2'
  };

  const preset = document.getElementById('query-preset');
  const editor = document.getElementById('cypher-query');
  const runButton = document.getElementById('run-query');
  const status = document.getElementById('query-status');
  const head = document.getElementById('results-head');
  const body = document.getElementById('results-body');

  function displayValue(value) {
    if (value === null || value === undefined) return '—';
    if (typeof value === 'object') return JSON.stringify(value);
    return String(value);
  }

  function renderRows(rows) {
    if (!Array.isArray(rows) || rows.length === 0) {
      head.innerHTML = '<tr><th>Result</th></tr>';
      body.innerHTML = '<tr><td class="empty-results">The query returned no records.</td></tr>';
      return;
    }
    const columns = Array.from(new Set(rows.flatMap((row) => Object.keys(row))));
    head.replaceChildren();
    const headerRow = document.createElement('tr');
    columns.forEach((column) => {
      const th = document.createElement('th');
      th.textContent = column;
      headerRow.appendChild(th);
    });
    head.appendChild(headerRow);
    body.replaceChildren();
    rows.forEach((row) => {
      const tr = document.createElement('tr');
      columns.forEach((column) => {
        const td = document.createElement('td');
        td.textContent = displayValue(row[column]);
        tr.appendChild(td);
      });
      body.appendChild(tr);
    });
  }

  preset.addEventListener('change', () => {
    editor.value = presets[preset.value] || presets.all;
  });

  runButton.addEventListener('click', async () => {
    const query = editor.value.trim();
    if (!query) {
      status.textContent = 'Enter a query first';
      return;
    }
    runButton.disabled = true;
    runButton.textContent = 'Running…';
    status.textContent = 'Executing against Neo4j';
    try {
      const response = await fetch('/api/cypher', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query })
      });
      const result = await response.json();
      if (!response.ok) throw new Error(result.detail || 'Query failed');
      renderRows(result.rows);
      status.textContent = result.count + ' record(s)';
    } catch (error) {
      head.innerHTML = '<tr><th>Query status</th></tr>';
      body.replaceChildren();
      const tr = document.createElement('tr');
      const td = document.createElement('td');
      td.className = 'empty-results';
      td.textContent = error.message;
      tr.appendChild(td);
      body.appendChild(tr);
      status.textContent = 'Query failed';
    } finally {
      runButton.disabled = false;
      runButton.textContent = '▶ Run query';
    }
  });

  document.getElementById('refresh-button').addEventListener('click', () => {
    window.location.reload();
  });

  document.getElementById('logout-button').addEventListener('click', async () => {
    try {
      await fetch('/api/logout', { method: 'POST' });
    } finally {
      window.location.href = '/login';
    }
  });
})();
