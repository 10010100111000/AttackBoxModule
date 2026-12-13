---
category: Web Security
tags:
  - Path Traversal
  - JWT
  - SQLi
summary: 餐厅预订平台允许顾客管理预约，员工通过后台维护预订记录。请检查会话与预订数据处理的安全边界。
level: hard
lab: yummy
---

Yummy 是一家餐厅的在线预订平台。顾客可以注册账户、预约座位并查看自己的预约记录，员工则通过后台维护预订信息。

请从公开站点开始，检查顾客会话与员工预订管理功能的安全边界，分别找到网站服务器和预订数据库中保存的 Flag。

**访问入口：** http://yummy.trytopwn.test/

请将靶机 IP 映射到 yummy.trytopwn.test。

~~~quiz
title: 网站服务器上的 Flag
kind: flag
prompt: |
  通过预订网站开展安全评估，找到并提交运行该网站的服务器上保存的完整 Flag。
answer: "TTP{0f74e091d09bb951}"
match: trim
hint: |
  检查日历导出功能如何处理用户请求的文件名，以及返回内容是否超出正常预订业务范围。
~~~

~~~quiz
title: 确认会话令牌的签名算法
kind: question
prompt: |
  登录后签发的会话 JWT 在 Header 中声明的签名算法是什么？请提交标准算法名称。
answer: "RS256"
match: trim
hint: |
  检查登录后收到的会话令牌，解码 Header 并查看 alg 字段。
~~~

~~~quiz
title: 识别预订排序参数
kind: question
prompt: |
  员工预订后台的排序请求中，控制排序方式的 HTTP 参数名称是什么？
answer: "sort"
match: trim
hint: |
  捕获切换预订列表排序方式时发出的请求，比较请求中的参数名称。
~~~

~~~quiz
title: 预订数据库中的 Flag
kind: flag
prompt: |
  找到并提交 Yummy 预订业务所使用的数据库中保存的完整 Flag。
answer: "TTP{a5eeba8d3ca26057}"
match: trim
hint: |
  检查员工预订管理功能如何查询和返回数据，留意正常页面之外是否还存在可访问的业务记录。
~~~
