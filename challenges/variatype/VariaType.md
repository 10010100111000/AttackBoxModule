---
summary: "客户验收之前，一套字体要经过制作和交付两个环节。"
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

# 字体交付

VariaType 为客户制作可变字体。客户提交字体素材后，可以在交付前查看处理结果，确认字体是否符合要求。

访问入口为 `http://variatype.test/`。请在本机 `hosts` 文件中将以下域名映射到靶机 IP。

`variatype.test`、`portal.variatype.test`

~~~quiz
title: 字体处理操作员
kind: flag
prompt: |
  提交字体处理操作员账户持有的完整 Flag。
answer: "TTP{vty4m6q2p7k3d5wx}"
match: trim
hint: |
  确认 Web 服务的执行身份后，继续调查负责处理客户提交内容的自动化流程，留意它实际使用的系统账户。
~~~

~~~quiz
title: 最终提交 · 系统管理员
kind: flag
prompt: |
  提交系统管理员账户持有的完整 Flag。
answer: "TTP{r7d2k5m9x4q6v3pz}"
match: trim
hint: |
  获得操作员账户后，审查该账户能够使用的高权限维护功能，关注下载与安装操作的权限边界。
~~~
