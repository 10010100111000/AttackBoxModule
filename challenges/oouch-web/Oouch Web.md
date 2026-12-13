---
category: Web Security
tags:
  - CSRF
  - OAuth
summary: Oouch 的社区门户支持外部身份登录，成员也可以向站点团队提交消息。检查账户关联与管理员功能之间的访问边界，取得管理员专属区域中的 Flag。
level: hard
lab: oouch
---

你正在对 Oouch Community Services 开展一次 Web 应用安全测试。该平台由 Consumer 社区门户和 Authorization 身份授权服务组成，用户可以将外部身份关联到自己的社区账户。平台还提供 Contact 功能，供用户向站点管理员提交消息。

请从公开服务入手，检查两个应用之间的 OAuth 账户关联流程，以及管理员处理用户提交内容时的访问行为。评估普通用户是否能够利用这些功能影响其他用户的账户，并尝试取得管理员专属区域的访问权限。

**访问入口：** FTP（21/tcp）、Consumer（5000/tcp）和 Authorization（8000/tcp）。

请在攻击机的 hosts 文件中将靶机 IP 分别映射到以下两个主机名：

```text
<TARGET_IP> consumer.oouch.test auth.oouch.test
```

~~~quiz
title: Consumer 账户关联请求的状态参数
kind: question
prompt: |
  Consumer 发起 OAuth 账户关联时，授权请求使用哪个参数携带随机状态值？
answer: "state"
match: trim
~~~

~~~quiz
title: 账户关联结果的回调路径
kind: question
prompt: |
  Authorization 完成授权后，Consumer 用于接收账户关联结果的回调路径是什么？
answer: "/oauth/connect/token"
match: trim
~~~

~~~quiz
title: 管理员处理成员提交内容的功能
kind: question
prompt: |
  Consumer 中哪个功能会将成员提交的消息交由管理员处理？
answer: "Contact"
match: trim
~~~

~~~quiz
title: 账户关联漏洞类型
kind: question
prompt: |
  如果攻击者能够诱导管理员浏览器在管理员已登录的状态下执行攻击者准备的账户关联请求，这类漏洞属于哪一种 Web 攻击？
answer: "CSRF"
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
