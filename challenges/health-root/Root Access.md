---
category: Linux Privilege Escalation
tags:
  - SSRF
  - SQLi
  - Password Cracking
  - Credential Reuse
  - SSH
  - Cron
summary: Health 的监控任务会被保存并交由后台定时执行；任务记录可能同时影响服务访问范围与主机维护权限。
level: medium
lab: health
---

Health Monitoring Tool 允许运维人员测试 URL 并创建周期性监控任务。请从靶机初始状态开始，完成对监控应用及其所在 Linux 主机的完整评估。沿着任务从创建到后台执行的过程，继续调查普通账户与系统维护任务之间的权限边界。

请依次提交以下三项内容：

~~~quiz
title: 内部用户资料的描述内容
kind: flag
prompt: |
  请提交 Health 内部用户资料中 `description` 字段保存的完整内容。
answer: "TTP{j6jijotrg24frqx2}"
match: trim
hint: |
  从 URL 检查功能入手，留意服务端实际获取的响应内容，以及它与监控结果之间的关系。
~~~

~~~quiz
title: 普通用户的个人文件
kind: flag
prompt: |
  请提交 Health 主机普通 Linux 用户个人目录中 `user.txt` 文件保存的完整内容。
answer: "TTP{pp6pe5nie54g4cpa}"
match: trim
hint: |
  取得主机访问后，确认当前账户身份，并检查该账户能够读取的个人资料。
~~~

~~~quiz
title: 系统管理员的个人文件
kind: flag
prompt: |
  请提交 Health 主机系统管理员个人目录中 `root.txt` 文件保存的完整内容。
answer: "TTP{lzcdqyhcck2pynnu}"
match: trim
hint: |
  普通用户阶段之后，检查后台定时任务如何使用已保存的监控配置，以及任务实际运行时的权限。
~~~
