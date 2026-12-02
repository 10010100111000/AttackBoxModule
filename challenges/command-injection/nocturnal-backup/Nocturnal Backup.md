---
summary: 审计管理面板的备份命令构造，利用换行符和 Tab 绕过字符黑名单，在 www-data 边界读取 Web Flag。
level: medium
lab: nocturnal
---

# 场景

你已经通过 IDOR 泄露的文档获得管理员登录凭据。管理面板提供一个带密码保护的备份功能，接下来需要审计它如何处理输入。

# 任务

检查备份功能的输入过滤和服务端命令构造。利用换行符结束原命令，并使用 Tab 作为参数分隔符执行额外命令。确认命令以 www-data 身份运行，并读取 Web RCE Flag。

```quiz
title: Nocturnal Backup
kind: flag
prompt: 通过备份功能中的命令注入，在 www-data 权限下读取并提交 Web RCE Flag。
answer: "TTP{bbbbbbbbbbbbbbbb}"
match: trim
hint: 过滤器阻止了空格和常见 shell 元字符，但没有覆盖所有 ASCII 空白字符。
```
