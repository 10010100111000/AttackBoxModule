---
category: Web Security
tags:
  - Authentication Bypass
  - Credential Reuse
summary: "客户看到的是项目案例，内容团队负责让它们保持更新。"
level: medium
lab: devvortex
---

# 官网运营

Devvortex 把服务介绍和客户案例放在官网。内容团队负责更新页面，访客可以通过联系表单咨询项目。

网站使用 HTTP，端口为 `80`。

~~~quiz
title: 内容管理系统
kind: question
prompt: |
  内容团队使用的 CMS 叫什么？请按产品名的原始拼写作答。
answer: "Joomla"
hint: |
  网站品牌与发布文章所用的软件可能不同。
match: ignore-case
~~~

~~~quiz
title: 内容管理系统版本
kind: question
prompt: |
  这套 CMS 的完整版本号是多少？只填版本号。
answer: "4.2.6"
hint: |
  请区分核心程序、主题和扩展各自的版本。
match: trim
~~~

~~~quiz
title: 响应的媒体类型
kind: question
prompt: |
  按照 JSON:API 规范，响应的媒体类型是什么？只填类型和子类型。
answer: "application/vnd.api+json"
hint: |
  媒体类型包含一个斜杠。不要附带响应头名称或字符集参数。
match: ignore-case
~~~

~~~quiz
title: 识别访问控制参数
kind: question
prompt: |
  哪个查询参数会覆盖 API 路由中控制公共访问的默认值？
answer: "public"
hint: |
  对照请求中的查询字段与 API 路由自身的访问属性，关注两者的优先级。
match: trim
~~~

~~~quiz
title: 网站服务账户
kind: question
prompt: |
  运行内容管理系统的 Web 进程属于哪个 Linux 账户？
answer: "www-data"
hint: |
  网站编辑是应用角色。处理页面请求的进程另有系统身份。
match: trim
~~~

~~~quiz
title: 最终提交 · 网站服务账户
kind: flag
prompt: |
  提交网站服务账户的完整 Flag。
answer: "TTP{ijxgfqrlht3dvvgu}"
hint: |
  本题需要提交该服务账户的 Flag，用户名本身不能作为答案。
match: trim
~~~
