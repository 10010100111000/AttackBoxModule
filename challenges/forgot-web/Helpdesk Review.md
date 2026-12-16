---
category: Web Security
tags:
  - HTTP Host Header
  - Web Cache Deception
  - Access Control
summary: Forgot Helpdesk 的管理员审阅流程会访问用户提交的工单链接；检查该响应在缓存中的处理方式，确认管理员工单是否会暴露给未登录访客。
level: medium
lab: forgot
---

Forgot Helpdesk 为员工提供账户恢复、工单跟踪和内部支持。请从公开支持门户开始，检查账户恢复链接的生成方式，以及管理员审阅工单时使用的页面和缓存行为。

通过支持门户的正常业务流程，找到管理员工单中仅供内部使用的审阅信息，并提交其中的 Flag。本题在取得管理员工单内容后结束，不需要登录 SSH 或进行主机权限提升。

**访问入口：** `http://<靶机 IP>:80/`。Varnish 与 Flask 接受直接 IP 访问，无需配置 hosts 或额外域名。账户恢复链接会使用请求中的 Host 信息；请观察正常请求与修改 Host 后生成的链接有何不同。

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
title: 密码重置链接的后台处理
kind: question
prompt: |
  账户恢复请求提交后，后台自动化流程会对生成的重置链接执行什么操作？
answer: "访问重置链接"
match: trim
hint: |
  让重置链接指向一个你能够接收请求的地址，观察后台随后发出的 HTTP 请求。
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
title: 管理员工单中的内部审阅标记
kind: flag
prompt: |
  请提交从管理员工单内部审阅信息中取得的完整 Flag。
answer: "TTP{q7m4n2v8c5p3x6kd}"
match: trim
hint: |
  获取管理员审阅页面后，检查工单中面向内部人员的备注信息，而不只是面向用户展示的工单正文。
~~~
