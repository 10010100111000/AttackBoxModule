---
category: Linux Privilege Escalation
tags:
  - XSS
  - Command Injection
  - Path Traversal
  - Sudo
  - Cron
summary: "相册里的内容由用户管理，整套图库又由谁负责？"
level: medium
lab: imagery
---

# 图库维护

Image Gallery 为每位用户提供个人相册。上传照片后，用户可以在线调整图片，再把处理好的版本保存下来。

~~~quiz
title: 主机普通用户
kind: flag
prompt: |
  提交主机上普通用户账户的完整 Flag。
answer: "TTP{f46lfaxuu6ixli6d}"
match: trim
~~~

~~~quiz
title: 最终提交 · Linux root 账户
kind: flag
prompt: |
  提交 Linux 主机上 `root` 账户的完整 Flag。
answer: "TTP{fnucmoxulklmboxa}"
match: trim
~~~
