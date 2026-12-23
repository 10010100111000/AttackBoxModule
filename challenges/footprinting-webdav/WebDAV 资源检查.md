---
category: Linux Fundamentals
level: easy
lab: footprinting
summary: 核查团队 WebDAV 共享的资源发现、访问身份与文件写入边界。
tags:
  - WebDAV
---
# WebDAV 资源检查

Northstar 的维护团队将旧客户端配置和归档资料放在 WebDAV 共享中。近期整理时，团队发现公开资料与受限归档的访问边界并不清楚。

请检查共享向客户端公开的协议能力、资源与访问权限，并确认不同访问身份实际能够读取或修改的内容。

~~~quiz
title: WebDAV 能力声明
kind: question
prompt: OPTIONS 响应中的 DAV 字段声明了哪些类级别？
answer: "1,2"
hint: 检查服务器对 OPTIONS 请求返回的 DAV 响应头。
match: trim
~~~

~~~quiz
title: 资源枚举状态码
kind: question
prompt: 成功执行 PROPFIND 资源枚举时，服务器返回的 HTTP 状态码是什么？
answer: "207"
hint: 留意多状态响应的 HTTP 状态码，而不只是 XML 正文。
match: trim
~~~

~~~quiz
title: 直接子资源枚举
kind: question
prompt: PROPFIND 使用哪个 Depth 值可以返回集合的直接子资源？
answer: "1"
hint: 对比 Depth 0 与 Depth 1 的多状态响应。
match: trim
~~~

~~~quiz
title: 受限集合认证方案
kind: question
prompt: 访问受限集合时，WWW-Authenticate 响应头要求使用哪种 HTTP 认证方案？
answer: "Basic"
hint: 检查未提供凭据时服务器返回的认证质询。
match: trim
~~~

~~~quiz
title: 文件写入拒绝状态
kind: question
prompt: 使用有效账户提交 PUT，但服务器的只读方法策略拒绝该方法时，返回的 HTTP 状态码是什么？
answer: "405"
hint: 这是服务器明确拒绝不允许的 HTTP 方法，而不是文件系统写入失败。
match: trim
~~~

~~~quiz
title: 公开维护文档标记
kind: flag
prompt: 提交从公开维护文档正文中取得的完整标记值。
answer: "TTP{footprinting_webdav_8d10b4}"
hint: 通过 WebDAV 资源发现定位文档，再读取实际文件内容。
match: trim
~~~

~~~quiz
title: 受限季度归档标记
kind: flag
prompt: 提交从受限季度归档正文中取得的完整标记值。
answer: "TTP{footprinting_webdav_private_5c72a1}"
hint: 先确认受限集合的认证要求，再使用已发现的客户端资料访问归档。
match: trim
~~~
