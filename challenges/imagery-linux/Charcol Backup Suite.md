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

访问入口为 `http://<靶机IP>:8000/`。

~~~quiz
title: 普通用户
kind: flag
prompt: |
  提交普通用户持有的完整 Flag。
answer: "TTP{f46lfaxuu6ixli6d}"
match: trim
~~~

~~~quiz
title: 最终提交 · 系统管理员
kind: flag
prompt: |
  提交系统管理员持有的完整 Flag。
answer: "TTP{fnucmoxulklmboxa}"
match: trim
~~~
