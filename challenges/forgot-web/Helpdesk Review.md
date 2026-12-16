---
category: Web Security
tags:
  - HTTP Host Header
  - Web Cache Deception
summary: Forgot Helpdesk 的管理员审阅流程会访问用户提交的工单链接；检查该响应在缓存中的处理方式，确认管理员工单是否会暴露给未登录访客。
level: medium
lab: forgot
---

Forgot Helpdesk 为员工提供账户恢复、工单跟踪和内部支持。请从公开支持门户开始，检查账户恢复流程与管理员审阅页面的安全边界，确认内部工单信息是否可能被未授权访问。

通过支持门户的正常业务流程，找到管理员工单中仅供内部使用的审阅信息，并提交其中的完整 Flag。

**访问入口：** `http://<靶机 IP>:80/`。Varnish 与 Flask 接受直接 IP 访问，无需配置 hosts 或额外域名。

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
title: 后台访问重置链接的请求方法
kind: question
prompt: |
  后台自动化服务访问密码重置链接时，使用哪一种 HTTP 请求方法？
answer: "GET"
match: trim
hint: |
  在你控制的回调服务上观察收到的请求行，确认请求方法。
~~~

~~~quiz
title: 管理员审阅链接的缓存路径特征
kind: question
prompt: |
  管理员审阅 URL 中包含哪个路径片段时，会被 Varnish 规则纳入缓存处理？
answer: "/static"
match: trim
hint: |
  对照不同 URL 路径的响应缓存行为，留意路径中触发缓存规则的部分。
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
