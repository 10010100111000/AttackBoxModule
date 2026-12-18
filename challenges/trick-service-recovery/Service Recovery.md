---
summary: "普通用户能够参与系统维护，这些日常职责是否授予了超出预期的权限？"
level: hard
category: Linux Privilege Escalation
tags:
  - Sudo
  - Fail2ban
  - SQLi
  - Path Traversal
  - LFI
  - DNS
  - SSH
lab: trick
---

运维团队发现一项自动化服务在处理异常连接时，可能拥有超出预期的系统权限。你接手这台主机，负责查清维护流程是否安全。

~~~quiz
title: Payroll 数据库 Flag
kind: flag
prompt: |
  提交 Payroll 业务数据库中取得的完整 Flag。
answer: "TTP{xorlezclchqfamyw}"
match: trim
hint: |
  从目标主机的网络服务开始调查，识别业务入口与数据访问边界。
~~~

~~~quiz
title: File Disclosure Flag
kind: flag
prompt: |
  提交受限运营审计材料中保存的完整 Flag。
answer: "TTP{rkauwb2tx4wdmj6p}"
match: trim
hint: |
  检查数据库服务的文件读取能力，以及应用账户能够访问的系统文件。
~~~

~~~quiz
title: Marketing 用户 Flag
kind: flag
prompt: |
  提交主机普通用户主目录中保存的完整 User Flag。
answer: "TTP{x4onlgicwazpqipo}"
match: trim
hint: |
  继续调查站点文件访问功能，确认 Web 服务账户与主机登录账户之间的权限边界。
~~~

~~~quiz
title: Root Flag
kind: flag
prompt: |
  提交目标主机 root 权限阶段的完整 Flag。
answer: "TTP{ofyezogqp77u3gng}"
match: trim
hint: |
  取得普通账户访问后，检查 sudo 授权、Fail2ban 服务配置及其 action 文件的权限。
~~~
