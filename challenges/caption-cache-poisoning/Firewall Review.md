---
category: Web Security
tags:
  - Web Cache Poisoning
  - XSS
summary: "Caption Networks 的客户门户提供设备清单与审计服务。请检查公开业务的访问边界，并确认敏感记录是否受到妥善保护。"
level: hard
lab: caption
---

Caption Networks 为分布在不同地区的客户维护防火墙和路由设备。运营团队会定期检查设备清单，并在业务系统中记录审计结果。

请从公开客户门户开始，检查站点的正常业务与访问控制，确认客户信息在不同业务角色之间的访问边界。

**访问入口：**

- 客户门户：`http://caption.ttp/`
- 代码托管站点：`http://<靶机IP>:8080/`

**主机映射：** 将平台提供的目标 IP 映射到 `caption.ttp`。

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
