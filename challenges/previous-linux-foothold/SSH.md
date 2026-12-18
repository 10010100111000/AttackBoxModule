---
category: Linux Fundamentals
tags:
  - Next.js
  - Authentication Bypass
  - Path Traversal
  - File Read
  - Credential Recovery
  - SSH
summary: PreviousJS 的开发者账户同时维护应用主机。检查公开应用暴露的信息是否也能用于主机身份验证。
level: medium
lab: previous
---

# Developer Account

PreviousJS 服务由 Linux 主机上的开发者账户维护。初始业务域名为 previous.test，请将其映射到靶机 IP。调查公开应用暴露的信息，确认应用配置是否泄露了可用于主机身份验证的凭据，并验证恢复的凭据是否能够用于登录开发者账户。

~~~quiz
title: 获取文档门户的 Flag
kind: flag
prompt: |
  绕过文档门户的访问限制，提交页面展示的完整 Web Flag。
answer: "TTP{gm2sdquxjthdr77i}"
match: trim
hint: |
  对比匿名访问和正常登录后的 Docs 响应。检查 Next.js Middleware 使用的子请求标识，以及当前 Next.js 版本是否存在相关的授权绕过问题。
~~~

~~~quiz
title: 获取下载服务的 Flag
kind: flag
prompt: |
  检查示例下载接口的文件路径处理，读取并提交完整 File Flag。
answer: "TTP{6vmfoel4dhdxijrn}"
match: trim
hint: |
  检查下载接口如何把 example 参数转换为本地文件路径。除了应用示例目录，也应关注路径规范化和文件读取范围。
~~~

~~~quiz
title: 获取 Linux 普通用户的 Flag
kind: flag
prompt: |
  恢复有效主机凭据，通过 SSH 登录 Jeremy 并提交 User Flag。
answer: "TTP{ybwoppvfwgcv5ey3}"
match: trim
hint: |
  下载接口可以读取应用目录之外的文件。检查应用保存的认证配置与主机账户之间的关系，再确认恢复的信息能否用于 SSH 登录。
~~~
