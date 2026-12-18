---
category: Linux Fundamentals
tags:
  - Password Cracking
  - SSH
  - IDOR
  - Command Injection
summary: 应用服务账户与主机登录账户使用不同的身份体系。检查应用数据中是否保存了可用于系统登录的凭据。
level: easy
lab: nocturnal
---

Nocturnal 的 Web 应用与 Linux 主机使用不同的账户体系。请从目标主机的公开业务入口开始，完成文档访问和备份功能的前置利用，再调查应用服务账户可访问的配置文件与数据库，恢复普通系统用户的登录凭据，并验证 SSH 访问权限。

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
