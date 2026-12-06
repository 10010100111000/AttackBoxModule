(function () {
  'use strict';

  var form = document.getElementById('bounty-report');
  if (!form) return;

  function escapeXmlText(value) {
    return String(value)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;');
  }

  function encodeBase64Utf8(value) {
    var bytes = new TextEncoder().encode(value);
    var binary = '';
    for (var offset = 0; offset < bytes.length; offset += 0x8000) {
      binary += String.fromCharCode.apply(null, bytes.subarray(offset, offset + 0x8000));
    }
    return btoa(binary);
  }

  form.addEventListener('submit', function (event) {
    event.preventDefault();

    var xml = '<?xml version="1.0" encoding="UTF-8"?>\n' +
      '<bugreport>' +
      '<title>' + escapeXmlText(document.getElementById('exploitTitle').value) + '</title>' +
      '<cwe>' + escapeXmlText(document.getElementById('cwe').value) + '</cwe>' +
      '<cvss>' + escapeXmlText(document.getElementById('cvss').value) + '</cvss>' +
      '<reward>' + escapeXmlText(document.getElementById('reward').value) + '</reward>' +
      '</bugreport>';

    fetch('/tracker_diRbPr00f314.php', {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body: new URLSearchParams({ data: encodeBase64Utf8(xml) }).toString()
    })
      .then(function (response) {
        if (!response.ok) throw new Error('HTTP ' + response.status);
        return response.text();
      })
      .then(function (html) {
        document.getElementById('return').innerHTML = html;
      })
      .catch(function (error) {
        console.error('Bounty report submission failed:', error);
        document.getElementById('return').textContent = 'Unable to submit report. Please try again.';
      });
  });
}());
