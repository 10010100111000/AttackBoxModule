---
category: Web Security
tags:
  - Insecure Deserialization
summary: 一封看似普通的内部邮件，可能保留着系统迁移前后的业务记录。
level: easy
lab: outbound
---

Outbound 为员工提供 Webmail 服务，并保存员工往来记录。请从靶机初始状态开始，自行侦察公开服务，检查 HTTP 响应并按实际返回的重定向识别 Webmail 主机名。进入正常邮箱业务后，调查员工往来记录与账户访问边界，提交本阶段要求的验证结果。题面不预先提供域名、端口清单、登录会话或账户凭据。

**访问入口：** http://<靶机IP>:80/。如果服务返回重定向，请根据 Location 响应头识别 mail.outbound.test，再将发现的主机名映射到靶机 IP。

~~~quiz
title: 获取邮件服务的内部审计 Flag
kind: flag
prompt: |
  提交邮件服务阶段对应的完整 Flag。
answer: "TTP{4uckdd2bwoek2h67}"
match: trim
~~~

~~~quiz
title: 获取 Jacob 邮箱迁移记录中的 Flag
kind: flag
prompt: |
  提交员工邮箱记录阶段对应的完整 Flag。
answer: "TTP{ukazt5koihnwrw3v}"
match: trim
~~~
