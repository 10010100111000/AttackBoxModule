---
category: Web Security
tags:
  - Command Injection
  - IDOR
summary: 管理员备份功能会处理用户提供的归档密码。检查输入过滤与实际命令执行之间的边界。
level: medium
lab: nocturnal
---

Nocturnal 的文档服务提供管理员备份功能。请从公开站点开始，独立完成文档访问边界调查，确认管理员账户信息，再检查备份流程如何处理用户提供的密码。

**访问入口：** `http://<靶机 IP>:80/`

检查备份流程如何处理用户提供的密码，完成安全边界验证后提交对应的 Web Flag。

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
  利用备份功能中的输入处理缺陷取得应用服务账户的命令执行能力，并提交对应的完整 Flag。
answer: "TTP{n52sjboqoin3oc4k}"
match: trim
hint: |
  先检查管理员页面提供的 PHP 源码，追踪备份密码从表单到系统命令的处理过程。注意过滤规则是否覆盖了所有可作为命令分隔符或参数分隔符的字符。
```
