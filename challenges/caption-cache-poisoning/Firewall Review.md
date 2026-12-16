---
category: Web Security
tags:
  - Web Cache Poisoning
  - XSS
summary: "Caption Networks 的防火墙清单由主管定期复核。检查门户如何处理转发请求头，以及共享缓存是否会把访客内容交给其他访问者。"
level: hard
lab: caption
---

Caption Networks 为分布在不同地区的客户维护防火墙和路由设备。运营团队会定期检查设备清单，并将审计结果保存在主管可访问的业务记录中。

请从公开客户门户开始，检查防火墙清单的响应内容与缓存行为，最终取得主管审计记录中的 Web Flag。

**访问入口：** `http://caption.ttp/`

**主机映射：** 将平台提供的目标 IP 映射到 `caption.ttp`。边缘代理会把其他 Host 的初始请求重定向到该域名。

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
  提交 Caption Networks 网络主管审计记录中保存的完整 Web Flag。
answer: "TTP{m4k7q2v6c3x5b7nd}"
match: trim
hint: |
  留意主管会定期访问的防火墙清单。确认共享缓存中的内容能否影响另一浏览器的页面，再检查主管权限下的审计记录。
~~~
