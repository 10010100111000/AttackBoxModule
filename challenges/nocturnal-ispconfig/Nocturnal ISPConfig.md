---
category: Linux Privilege Escalation
tags:
  - PHP Code Injection
  - Credential Reuse
  - SSH
  - Password Cracking
  - IDOR
  - Command Injection
summary: 主机内部运行着未直接对外开放的管理面板。完成 Web 与 SSH 前置路径后，检查内部服务的可达性、凭据复用和管理功能的代码执行边界。
level: medium
lab: nocturnal
---

从目标主机的公开业务入口开始，完成文档访问、备份功能和普通系统用户访问等前置路径；随后调查主机内部管理服务的可达性、账户认证及其代码执行边界，最终取得 root 权限并提交 Root Flag。

```quiz
title: 获取文档访问阶段的 Flag
kind: flag
prompt: |
  提交从团队文档越权访问阶段取得的完整 Web Flag。
answer: "TTP{w5mphsxgy24woo6k}"
match: trim
hint: |
  观察正常文档查看请求如何指定文件所有者和文件名，并比较不同用户名对应的响应。
```

```quiz
title: 获取应用服务执行阶段的 Flag
kind: flag
prompt: |
  提交通过备份功能输入处理缺陷取得的应用服务账户 Flag。
answer: "TTP{n52sjboqoin3oc4k}"
match: trim
hint: |
  检查管理员备份流程的输入过滤与系统命令调用之间的边界。
```

```quiz
title: 获取主机普通用户的 Flag
kind: flag
prompt: |
  恢复应用数据库中普通系统用户的登录凭据，通过 SSH 登录并提交该用户的完整 Flag。
answer: "TTP{azxwrmwta65iiez3}"
match: trim
hint: |
  从应用服务账户可读取的配置文件和 SQLite 数据库入手。区分数据库中的密码摘要与明文密码，再验证恢复出的凭据是否能用于 SSH 登录。
```

```quiz
title: 获取 Root Flag
kind: flag
prompt: |
  利用内部 ISPConfig 管理功能中的代码注入漏洞取得 root 权限，并提交主机上的完整 Root Flag。
answer: "TTP{wargz3fx4rtsbav6}"
match: trim
hint: |
  SSH 登录后检查本机监听的服务，区分对外端口与仅绑定 loopback 的服务。确认管理面板版本、登录凭据的来源，以及语言编辑功能是否启用；再对照对应版本的官方安全公告。
```
