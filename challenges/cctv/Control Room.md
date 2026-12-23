---
category: Linux Privilege Escalation
level: medium
lab: cctv
summary: SecureVision's camera system is being migrated, but an older monitoring component remains connected to the control room. Audit the services and recover the final protected record.
tags:
  - SQLi
  - PCAP Analysis
  - Password Cracking
  - Credential Reuse
  - Command Injection
---

SecureVision is consolidating its camera operations after a series of maintenance issues. The public monitoring service is still online, and the control room has not yet been fully decommissioned.

The public site is hosted at \`cctv.ttp\`; use that hostname when opening the service.

~~~quiz
title: Archived monitoring record
kind: flag
prompt: Submit the Web Flag recovered from the monitoring system.
answer: "TTP{cctv_web_monitor_notes_8e4d6f2a}"
hint: The event list does not show every record retained by the monitoring database.
match: trim
~~~

~~~quiz
title: Staff account file
kind: flag
prompt: Submit the User Flag from the SecureVision staff account.
answer: "TTP{cctv_sa_mark_user_39a7b5c1}"
hint: A local backup log and the live service exchange provide different views of the same maintenance activity.
match: trim
~~~

~~~quiz
title: Control room system access
kind: flag
prompt: Submit the Root Flag obtained through the monitoring service's maintenance workflow.
answer: "TTP{cctv_motion_root_6d2f9a41}"
hint: The browser validates some camera settings before saving them, but the service receiving those settings has its own interpretation.
match: trim
~~~
