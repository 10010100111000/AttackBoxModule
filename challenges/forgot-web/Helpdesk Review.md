---
category: Web Security
tags:
  - HTTP Host Header
  - Web Cache Deception
  - Access Control
summary: "一张关于账户恢复的工单正等着管理员审阅。"
level: medium
lab: forgot
---

# 工单审阅

员工忘记密码或遇到登录问题时，可以在 Forgot Helpdesk 申请重置密码，也可以提交工单请支持团队处理。

网站使用 HTTP，端口为 `80`。

将靶机 IP 映射到 `forgot.trytopwn.test`，并通过该主机名访问站点。密码重置流程会使用请求中的 Host。

~~~quiz
title: 密码恢复链接使用的请求头
kind: question
prompt: |
  密码恢复页面生成完整重置链接时，使用哪个 HTTP 请求头中的主机信息？请填写请求头名称。
answer: "Host"
match: trim
hint: |
  观察提交账户恢复请求时，应用如何决定重置链接中的主机名。
~~~

~~~quiz
title: 后台访问重置链接的组件
kind: question
prompt: |
  哪个后台组件会读取待处理的密码重置链接，并访问其中保存的 URL？
answer: "Reset-link visitor"
match: trim
hint: |
  区分处理用户提交的密码恢复请求的 Web 路由，以及之后异步访问重置链接的后台流程。
~~~

~~~quiz
title: 管理员审阅链接的缓存路径特征
kind: question
prompt: |
  管理员审阅 URL 中包含哪个路径片段时，会被 Varnish 规则纳入缓存处理？
answer: "/static"
match: trim
hint: |
  对照 Varnish 的 URL 匹配规则与管理员审阅请求所使用的路径。
~~~

~~~quiz
title: 管理员响应的缓存漏洞类型
kind: question
prompt: |
  当静态资源路径与后端动态路由处理不一致，导致已认证页面被共享缓存时，这类漏洞通常称为什么？
answer: "Web Cache Deception"
match: trim
hint: |
  重点是缓存将动态的管理员页面误认为可缓存的静态资源，而不是攻击者修改了缓存内容。
~~~

~~~quiz
title: 最终提交 · 管理员工单中的内部审阅标记
kind: flag
prompt: |
  请提交从管理员工单内部审阅信息中取得的完整 Flag。
answer: "TTP{q7m4n2v8c5p3x6kd}"
match: trim
hint: |
  获取管理员审阅页面后，检查工单中面向内部人员的备注信息，而不只是面向用户展示的工单正文。
~~~
