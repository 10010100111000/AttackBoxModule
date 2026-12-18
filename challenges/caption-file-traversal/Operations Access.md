---
category: Linux Fundamentals
tags:
  - Web Cache Poisoning
  - XSS
  - HTTP Request Smuggling
  - SSRF
  - Path Traversal
  - SSH
summary: "Caption Networks 的运营人员使用内部系统查看业务记录。请评估对外业务与内部资源之间的访问边界，并取得运维账户的访问权限。"
level: hard
lab: caption
---

Caption Networks 的运营团队需要通过内部系统访问业务记录。请从平台提供的目标开始，检查对外业务的访问边界，取得运维账户的访问权限。

~~~quiz
title: 确认影响页面内容的请求头
kind: question
prompt: |
  防火墙页面将哪个 HTTP 请求头的值写入资源链接的 utm_source 参数？
answer: "X-Forwarded-Host"
match: trim
hint: |
  登录门户并查看防火墙清单的 HTML，比较请求头与页面生成的资源链接。
~~~

~~~quiz
title: 定位共享缓存页面
kind: question
prompt: |
  哪个 HTTP 路径的响应会由 Varnish 作为共享对象缓存？
answer: "/firewalls"
match: trim
hint: |
  检查 Varnish 响应头，并比较多次请求中的 Age、X-Cache 和 Cache-Control。
~~~

~~~quiz
title: 获取主管审计记录中的 Web Flag
kind: flag
prompt: |
  提交通过门户与主管审计流程取得的完整 Web Flag。
answer: "TTP{m4k7q2v6c3x5b7nd}"
match: trim
hint: |
  从门户登录和防火墙清单开始，检查转发请求头如何影响共享缓存，并确认主管浏览器是否会访问缓存内容。
~~~

~~~quiz
title: 确认代理升级协议
kind: question
prompt: |
  用于将 HTTP/1.1 连接升级为明文 HTTP/2 的协议名称是什么？
answer: "h2c"
match: trim
hint: |
  检查边缘代理处理 Upgrade 请求的方式，以及升级后后续请求是否仍经过原有路径 ACL。
~~~

~~~quiz
title: 确认内部下载功能的目标参数
kind: question
prompt: |
  日志下载路由使用哪个查询参数指定后端资源 URL？
answer: "url"
match: trim
hint: |
  从受保护的日志页面查看下载链接，并留意应用将哪个参数传递给后端 HTTP 客户端。
~~~

~~~quiz
title: 获取内部 SSH 日志中的 Proxy Flag
kind: flag
prompt: |
  提交内部 SSH 身份验证日志中保存的完整 Proxy Flag。
answer: "TTP{r7p3d6k2x5m7c4va}"
match: trim
hint: |
  进入受保护的日志页面后，检查 SSH 日志内容，并留意内部文件服务可访问的日志路径。
~~~

~~~quiz
title: 获取运维账户的 User Flag
kind: flag
prompt: |
  提交通过内部文件服务取得 SSH 凭据后，在运维账户个人目录中读取的完整 User Flag。
answer: "TTP{h5n2w7c4p6x3m7kd}"
match: trim
hint: |
  检查内部文件服务对隐藏文件和路径的处理方式，寻找 SSH 身份验证材料；随后使用真实 SSH 服务确认账户身份。
~~~
