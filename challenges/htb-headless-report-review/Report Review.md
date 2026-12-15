---
category: Web Security
tags:
  - Blind XSS
  - Stored XSS
  - HTTP Headers
  - Command Injection
summary: "客服人员会审查访客提交的支持请求，请检查请求数据进入内部浏览器后的安全边界。"
level: medium
lab: htb-headless
---

Headless 支持团队会处理访客请求，并使用内部浏览器审查报告。请从靶机初始状态开始，检查公开支持表单与内部报告处理流程，完成主机普通用户阶段的验证。

**公开入口：** `http://<靶机 IP>:5000/`。可直接通过靶机 IP 和端口访问，无需先进行端口侦察或配置 hosts。

本题在主机普通用户阶段结束，不要求完成系统管理员阶段。

~~~quiz
title: 识别被展示的客户端字段
kind: question
prompt: |
  管理员审查报告中，哪个 HTTP 请求头会作为客户端信息被展示？
answer: "User-Agent"
match: trim
hint: |
  检查报告页面展示的请求信息，留意客户端能够自行设置的请求头。
~~~

~~~quiz
title: 定位受保护的仪表板
kind: question
prompt: |
  内部系统健康报告页面的 HTTP 路径是什么？
answer: "/dashboard"
match: trim
hint: |
  检查公开页面和内部功能之间的路由边界，注意未登录访问时的响应。
~~~

~~~quiz
title: 确认命令执行身份
kind: question
prompt: |
  仪表板的报告生成功能执行系统命令时，使用哪个 Linux 用户身份？
answer: "dvir"
match: trim
hint: |
  使用无害的身份查询命令确认实际执行上下文。
~~~

~~~quiz
title: 获取主机普通用户的 Flag
kind: flag
prompt: |
  提交主机普通用户阶段对应的完整 Flag。
answer: "TTP{aaaaaaaaaaaaaaaa}"
match: trim
hint: |
  完成支持报告审查与仪表板访问路径后，读取 dvir 账户可访问的 Flag。
~~~
