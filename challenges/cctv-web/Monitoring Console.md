---
category: Web Security
level: easy
lab: cctv
summary: SecureVision is reviewing its camera monitoring records ahead of a system migration. Inspect the public monitoring service and recover the archived record requested by the operations team.
tags:
  - SQLi
---

SecureVision is preparing to migrate its camera monitoring service. The operations team wants an independent review of the records retained by the old system.

The public site is hosted at \`cctv.ttp\`; use that hostname when opening the service.

~~~quiz
title: Monitoring platform version
kind: question
prompt: Which ZoneMinder version is running in the monitoring console?
answer: "1.37.63"
hint: The console exposes its own version information.
match: trim
~~~

~~~quiz
title: Archived monitoring record
kind: flag
prompt: Submit the Web Flag recovered from the archived monitoring record.
answer: "TTP{cctv_web_monitor_notes_8e4d6f2a}"
hint: The normal event view is not necessarily a complete view of the stored records.
match: trim
~~~
