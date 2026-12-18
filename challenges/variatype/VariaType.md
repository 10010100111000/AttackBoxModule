---
summary: "字体工作室的生成、交付与后台验证流程相互关联。完成整条安全审查，验证操作员与 Root 账户的安全边界。"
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

检查字体生成、客户交付与后台验证流程之间的信任边界，确认外部提交的字体资料如何进入自动化处理，并调查处理账户与系统维护权限之间的关系，最终取得 root 权限。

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
title: 获取 Root Flag
kind: flag
prompt: |
  提交目标系统 Root 账户持有的完整 Flag。
answer: "TTP{r7d2k5m9x4q6v3pz}"
match: trim
hint: |
  取得字体处理操作员账户后，审查其能够使用的高权限维护功能，关注远程下载、文件写入位置与实际执行身份之间的权限边界。
~~~