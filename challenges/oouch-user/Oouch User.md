---
category: Linux Fundamentals
tags:
  - OAuth
  - CSRF
  - SSH
summary: Oouch 将成员门户与身份授权服务分开部署，已注册的应用可以访问 Authorization 提供的用户资源。调查身份服务的访问边界，取得目标 Linux 用户的 SSH 权限。
level: hard
lab: oouch
---

你正在对 Oouch Community Services 的身份授权服务开展进一步的安全测试。该服务负责处理外部应用的 OAuth 授权请求，并向已授权客户端提供用户资源。目标环境同时开放 FTP 和 SSH 服务，供用户获取公开信息及远程访问系统。

请从公开服务开始，检查 Authorization 的客户端注册、授权确认和资源访问流程，确认授权令牌能够读取哪些用户信息。尝试利用服务之间的信任关系取得目标 Linux 用户的 SSH 访问权限，并提交管理员资料区域和该用户目录中的 Flag。

**访问入口：** FTP（21/tcp）、Consumer（5000/tcp）、Authorization（8000/tcp）和 SSH（22/tcp）。

请在攻击机的 hosts 文件中将靶机 IP 分别映射到以下两个主机名：

```text
<TARGET_IP> consumer.oouch.test auth.oouch.test
```

~~~quiz
title: OAuth 应用使用的授权类型
kind: question
prompt: |
  Oouch Consumer 的 OAuth 客户端使用哪一种授权类型？
answer: "Authorization Code"
match: trim
~~~

~~~quiz
title: Authorization 提供 SSH 资料的资源接口
kind: question
prompt: |
  哪个 API 路径会返回当前授权用户的 SSH 连接资料？
answer: "/api/get_ssh/"
match: trim
~~~

~~~quiz
title: 管理员专属资料区中的 Flag
kind: flag
prompt: |
  取得管理员专属资料区的访问权限后，提交页面中显示的完整 Flag。
answer: "TTP{2b5d7f901a3c6e8f}"
match: trim
~~~

~~~quiz
title: 取得 SSH 用户 Flag
kind: flag
prompt: |
  使用从 Authorization 资源接口取得的 SSH 凭据登录 qtc，提交其个人目录中 user.txt 的完整内容。
answer: "TTP{4d6f8a0c2e5b7d91}"
match: trim
~~~
