---
category: Web Security
tags:
  - Next.js
  - Authentication Bypass
  - Path Traversal
  - File Read
summary: 文档站点提供项目示例下载。检查下载接口是否只能读取预期目录中的文件。
level: medium
lab: previous
---

# Download Review

PreviousJS 文档站点提供项目示例下载。维护团队认为下载接口只会返回示例目录中的文件。请检查文档访问边界，再验证下载接口是否严格限制了文件路径。

**访问入口：** http://previous.test/（请将 previous.test 映射到靶机 IP）。

~~~quiz
title: 获取文档门户的 Flag
kind: flag
prompt: |
  绕过文档门户的访问限制，提交页面展示的完整 Web Flag。
answer: "TTP{gm2sdquxjthdr77i}"
match: trim
hint: |
  对比匿名访问和正常登录后的 Docs 响应。检查 Next.js Middleware 使用的子请求标识，以及当前 Next.js 版本是否存在相关的授权绕过问题。
~~~

~~~quiz
title: 获取下载服务的 Flag
kind: flag
prompt: |
  检查示例下载接口的文件路径处理，读取并提交完整 File Flag。
answer: "TTP{6vmfoel4dhdxijrn}"
match: trim
hint: |
  查看正常下载的示例文件，再检查下载接口如何把 example 参数转换为本地文件路径。比较普通文件名与包含目录跳转的相对路径所产生的响应。
~~~
