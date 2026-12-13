---
category: Linux Privilege Escalation
tags:
  - TOCTOU
summary: "编辑发布完内容，网站还需要有人持续维护。"
level: hard
lab: race
---

# 站点运维

Race 的编辑在后台维护网站内容。读者看到的是已经发布的页面，更新和发布工作由编辑团队负责。

~~~quiz
title: 主机普通用户
kind: flag
prompt: |
  提交主机上普通用户账户的完整 Flag。
answer: "TTP{rgusffnyyueeiuan}"
match: trim
hint: 获得应用侧访问后，继续观察主机上与站点相关的服务和账户信息。
~~~

~~~quiz
title: 最终提交 · Linux root 账户
kind: flag
prompt: |
  提交 Linux 主机上 `root` 账户的完整 Flag。
answer: "TTP{2fzmyk7kplrknl4l}"
match: trim
hint: 关注系统维护任务对文件的检查与后续使用是否始终针对同一个对象。
~~~
