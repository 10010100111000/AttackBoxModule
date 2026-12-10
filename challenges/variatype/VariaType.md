---
summary: "字体工作室的生成、交付与后台验证流程相互关联。完成整条安全审查，验证操作员与系统管理员账户的安全边界。"
level: medium
lab: variatype
category: Linux Privilege Escalation
tags:
  - File Upload
  - Path Traversal
  - Command Injection
  - Cron
  - Sudo
---

VariaType 的公开字体服务、客户门户和内部验证流程共同支撑日常交付。工作室希望确认，外部提交的字体资料进入后台处理后，是否会越过预期的账户与权限边界。

请从公开业务开始，完成整条环境审查，并提交字体验证操作员与系统管理员各自持有的 Flag。

**访问条件：** HTTP/80 与 SSH/22。将 variatype.test 与 portal.variatype.test 都解析到靶机地址。

~~~quiz
title: 获取字体处理操作员的 Flag
kind: flag
prompt: |
  提交字体处理操作员账户持有的完整 Flag。
answer: "TTP{vty4m6q2p7k3d5wx}"
match: trim
hint: |
  确认 Web 服务的执行身份后，继续调查负责处理客户提交内容的自动化流程，留意它实际使用的系统账户。
~~~

~~~quiz
title: 获取系统管理员的 Flag
kind: flag
prompt: |
  提交系统管理员账户持有的完整 Flag。
answer: "TTP{r7d2k5m9x4q6v3pz}"
match: trim
hint: |
  获得操作员账户后，审查该账户能够使用的高权限维护功能，关注下载与安装操作的权限边界。
~~~