---
category: Linux Fundamentals
tags:
  - HLS
  - Local File Read
  - SSH
summary: 媒体处理流程需要读取远程播放列表，确认该流程是否会越过预期的文件访问边界。
level: hard
lab: overgraph
---

# Media Processing

OverGraph 的媒体服务负责处理员工提交的视频。调查账户与管理工作流中产生的媒体任务，再检查服务端如何读取用户提交的播放列表，以及该流程是否会越过预期的文件访问边界并暴露普通系统用户的访问凭据。

~~~quiz
title: Onboarding Reference
kind: flag
prompt: |
  独立完成账户注册，并提交新账户私有 Inbox 中的完整 Flag。
answer: "TTP{a7m2k5q3p6x4v2zc}"
match: trim
hint: |
  检查 OTP 验证接口对 JSON 参数类型的处理方式，完成新账户注册并确认私有 Inbox 内容。
~~~

~~~quiz
title: Operations Review
kind: flag
prompt: |
  取得管理员控制台访问能力，提交私有 Operations Review 记录中的完整 Flag。
answer: "TTP{c4r7n2w6h5s3k7yp}"
match: trim
hint: |
  调查 GraphQL 任务归属查询、员工消息投递和管理员浏览器访问链接的流程，确认管理员授权信息如何暴露。
~~~

~~~quiz
title: Media Processing
kind: flag
prompt: |
  通过媒体处理流程取得普通系统用户的 SSH 访问能力，并提交 User Flag。
answer: "TTP{u7p3m6d2q5v4x7ka}"
match: trim
hint: |
  检查媒体上传与播放列表处理功能，留意服务端是否允许播放列表引用本地资源，以及不同协议组合如何影响文件读取范围。
~~~
