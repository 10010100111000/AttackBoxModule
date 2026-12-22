---
category: Linux Fundamentals
level: easy
lab: footprinting
summary: 检查一处 WebDAV 文件资源入口，确认远程客户端能够枚举和读取哪些维护资料。
tags:
  - WebDAV
---
# WebDAV 资源检查

文档团队使用 WebDAV 共享维护资料。该入口目前不要求登录，团队希望确认匿名客户端能够枚举的资源以及实际读取权限。

请使用支持 WebDAV 的客户端检查资源集合，并确认可访问的维护文件。

~~~quiz
title: WebDAV 维护标记
kind: flag
prompt: 提交你从 WebDAV 资源中取得的完整标记值。
answer: "TTP{footprinting_webdav_8d10b4}"
hint: 使用 PROPFIND 检查资源集合；注意响应中的 href 可能对文件名进行 URL 编码。
match: trim
~~~
