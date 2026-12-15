---
category: Web Security
tags:
  - SQLi
  - SSTI
  - Password Cracking
  - Credential Reuse
summary: 一家游戏门户的会员登录和个人资料功能出现异常。检查请求处理、账户数据和服务之间的信任边界，最终取得 Web 服务账户权限范围内的 Flag。
level: medium
lab: goodgames
---

一家游戏门户提供公开的游戏资讯、社区讨论和会员服务。近期的安全检查发现，部分账户功能的行为与预期不一致。

请从公开门户开始评估登录与账户管理流程，确认应用如何处理用户数据，以及不同服务之间是否正确隔离。完成评估后，取得 Web 服务账户权限范围内的 Flag。

公开门户使用 HTTP，端口为 `5000`，平台已提供该入口，可直接通过靶机 IP 和端口访问；无需先进行端口侦察或配置 hosts。发现内部管理站点后，若使用浏览器访问，再将题目中发现的主机名映射到同一靶机 IP；使用代理时也可以直接设置对应的 HTTP `Host` 头。

~~~quiz
title: 确认登录请求路径
kind: question
prompt: |
  捕获公开门户的登录请求后，表单提交使用的 HTTP 路径是什么？
answer: "/login"
match: trim
hint: |
  使用浏览器开发者工具或 HTTP 代理捕获登录表单提交，查看请求行中的路径，而不是根据按钮文字推断。
~~~

~~~quiz
title: 定位登录输入参数
kind: question
prompt: |
  登录请求中，哪个参数值会影响服务端用于查找账户的 SQL 条件？
answer: "email"
match: trim
hint: |
  检查捕获请求中的表单字段，逐个观察输入值变化对登录响应的影响。
~~~

~~~quiz
title: 确认 SQL 查询合并操作
kind: question
prompt: |
  将第二个 SELECT 的结果合并到原查询结果时，使用的 SQL 集合运算符是什么？
answer: "UNION"
match: trim
hint: |
  在确认输入能够影响查询后，观察第二个 SELECT 的结果如何并入原有结果集；注意 SQL 的集合运算符。
~~~


~~~quiz
title: 识别管理员账户
kind: question
prompt: |
  通过登录 SQLi 查询返回的用户记录，管理员账户的用户名是什么？
answer: "admin"
match: trim
hint: |
  检查查询返回记录中的 username 字段，确认实际账户名，而不是根据页面外观猜测。
~~~
~~~quiz
title: 取得管理员密码摘要
kind: question
prompt: |
  通过 SQLi 返回的管理员记录中，password 字段的完整摘要值是什么？
answer: "2b22337f218b2d82dfc3b6f77e7cb8ec"
match: trim
hint: |
  检查 SQL 查询返回记录中的 password 字段，并确认普通账户页面实际显示了哪个返回字段。
~~~

~~~quiz
title: 恢复管理员口令
kind: question
prompt: |
  对管理员密码摘要进行离线恢复后，得到的明文口令是什么？
answer: "superadministrator"
match: trim
hint: |
  使用离线字典对已取得的摘要进行恢复；不要把在线密码尝试当作密码审计的替代方式。
~~~

~~~quiz
title: 发现内部管理站点
kind: question
prompt: |
  通过管理员账户页面中的管理入口，发现的内部管理站点完整主机名是什么？
answer: "internal-administration.goodgames.trytopwn.test"
match: trim
hint: |
  查看 SQLi 恢复的管理员账户页面及其 HTML 源码，找到管理入口链接。链接中的主机名就是下一步需要访问的内部站点；不要先靠猜测子域名完成这一步。
~~~

~~~quiz
title: 确认模板命令执行身份
kind: question
prompt: |
  通过个人资料字段执行系统命令后，命令实际以哪个 Linux 用户身份运行？
answer: "augustus"
match: trim
hint: |
  确认个人资料内容会被服务端求值后，使用无害的身份查询命令检查执行上下文；不要把 Web 管理员账户与 Linux 用户混为一谈。
~~~

~~~quiz
title: 提交 Web Flag
kind: flag
prompt: |
  利用应用中的安全缺陷取得 Web 服务账户的命令执行能力，并提交该账户可读取的完整 Flag。
answer: "TTP{xzwq356ff42cladb}"
match: trim
hint: |
  确认命令执行的 Linux 身份后，检查该服务账户能够读取的目标文件，并提交其中的完整 Flag。
~~~
