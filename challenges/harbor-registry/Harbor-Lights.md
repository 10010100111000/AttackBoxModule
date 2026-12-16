---
category: Web Security
tags:
  - XSS
summary: "社区资料登记和编辑审核同时面向访客开放，请检查异常响应与编辑会话之间的信任边界。"
level: medium
lab: django-debug-xss
---

Harbor Registry allows visitors to register public handles and submit profile links for editorial review. Assess how the site handles registration errors and whether the editorial review process preserves the boundary between visitors and editors.

Obtain the Web Flag available to the editorial team.

**Access:** `http://<靶机 IP>:8000/`

~~~quiz
title: Editorial Web Flag
kind: flag
prompt: |
  Submit the complete Web Flag obtained through the site's editorial review workflow.
answer: "TTP{h3e54cpfnybnemfn}"
match: trim
hint: Compare the response to the first registration with the response to a repeated registration using the same handle. Then examine the HTML returned by the error page and how the editorial team reviews submitted links.
~~~
