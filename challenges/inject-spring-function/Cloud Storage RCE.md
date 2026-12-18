---
category: Web Security
tags:
  - Path Traversal
  - Expression Language Injection
summary: "社区云端图片服务允许访客上传并查看图片。请检查文件查看与内容处理流程中的安全边界。"
level: easy
lab: inject
---

Zodd Cloud 为社区成员提供图片上传与分享服务。请从正常图片上传和查看开始，调查服务端如何处理文件请求，并验证应用依赖中存在的安全问题，最终取得 Web Flag。

**访问入口：** `http://<靶机 IP>:8080/`

~~~quiz
title: 确认图片查看参数
kind: question
prompt: |
  图片查看请求中，用于指定文件名的查询参数是什么？
answer: "img"
match: trim
hint: |
  上传一张普通图片，观察页面生成的查看链接及其查询字符串。
~~~

~~~quiz
title: 确认应用依赖版本
kind: question
prompt: |
  应用构建配置中，spring-cloud-function-web 依赖声明的版本是什么？
answer: "3.2.2"
match: trim
hint: |
  检查应用构建配置，定位 Spring Cloud Function Web 的依赖声明。
~~~

~~~quiz
title: 确认路由表达式请求头
kind: question
prompt: |
  Spring Cloud Function 的路由接口从哪个 HTTP 请求头读取路由表达式？
answer: "spring.cloud.function.routing-expression"
match: trim
hint: |
  对照依赖版本对应的官方安全公告，检查路由功能如何接收表达式输入。
~~~

~~~quiz
title: 获取 Web Flag
kind: flag
prompt: |
  完成对图片服务安全边界的验证，提交取得的完整 Web Flag。
answer: "TTP{55lp2fk6qcryfsym}"
match: trim
hint: |
  将发现的依赖版本与官方安全公告对照，并关注应用如何处理请求中的表达式信息。
~~~
