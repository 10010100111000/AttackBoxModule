<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Bounty Report System - Beta</title>
  <link rel="stylesheet" href="/resources/site.css">
</head>
<body class="report-page">
  <main class="report-main">
    <p class="eyebrow">Bounty Hunters / Beta</p>
    <h1>Bounty Report System</h1>
    <p class="report-intro">Submit a test report using the fields below.</p>
    <form id="bounty-report" class="report-form">
      <label for="exploitTitle">Exploit title</label>
      <input id="exploitTitle" name="exploitTitle" placeholder="Exploit title" autocomplete="off" required>
      <label for="cwe">CWE</label>
      <input id="cwe" name="cwe" placeholder="CWE" autocomplete="off" required>
      <label for="cvss">CVSS score</label>
      <input id="cvss" name="cvss" placeholder="CVSS score" inputmode="decimal" autocomplete="off" required>
      <label for="reward">Bounty reward</label>
      <input id="reward" name="reward" placeholder="Bounty reward ($)" inputmode="numeric" autocomplete="off" required>
      <button type="submit">Submit report</button>
    </form>
    <div id="return" class="report-result" aria-live="polite"></div>
    <p class="report-footnote"><a href="/portal.php">Back to portal</a></p>
  </main>
  <script src="/resources/bountylog.js"></script>
</body>
</html>
