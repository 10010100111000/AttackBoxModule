---
category: Web Security
level: medium
lab: htb-mango
summary: 一套订单登录页面不会说明认证失败的原因，公开站点留下的组件信息却指向了另一种数据库。检查登录查询的构造方式，确认它是否真正验证了用户提供的口令。
tags:
  - Web
  - NoSQLi
---

目标开放 HTTP（80）和 HTTPS（443）服务。搜索站点看起来没有什么值得关注的内容，订单入口却一直无法解释异常登录行为。请从公开页面和服务信息入手，检查认证流程，并确认是否能够在不知道真实口令的情况下访问受保护页面。

如果发现证书或主机名线索，请按靶场环境配置必要的域名映射。

~~~quiz
title: 订单站点使用的数据库
kind: question
prompt: |
  公开的 Composer 依赖信息指向哪一种数据库？
answer: "MongoDB"
hint: |
  检查订单站点公开的 Composer 安装信息，留意数据库相关的依赖名称。
match: trim
~~~

~~~quiz
title: 证书中的订单主机名
kind: question
prompt: |
  TLS 证书中标识的订单站点主机名是什么？
answer: "staging-order.mango.ttp"
hint: |
  从 HTTPS 服务证书中查看 Common Name。
match: trim
~~~

~~~quiz
title: 查询操作符
kind: question
prompt: |
  哪个 MongoDB 查询操作符可以让字段匹配不等于指定值的记录？
answer: "$ne"
hint: |
  对比普通字符串值与嵌套查询操作符在表单提交后的差异。
match: trim
~~~

~~~quiz
title: 正则匹配操作符
kind: question
prompt: |
  哪个 MongoDB 查询操作符可以用来判断密码是否匹配指定的正则表达式？
answer: "$regex"
hint: |
  登录响应会随着密码前缀是否匹配而变化。
match: trim
~~~

~~~quiz
title: 订单系统内部参考值
kind: flag
prompt: |
  进入受保护的订单页面后，提交页面显示的完整内部服务参考值。
answer: "TTP{mngowebx7k2p4q6r}"
hint: |
  建立有效登录会话后，检查订单页面返回的业务信息。
match: trim
~~~
