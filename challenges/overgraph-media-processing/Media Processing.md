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

OverGraph 的媒体服务负责处理员工提交的视频。请从公开公司网站开始，独立完成账户注册和管理工作流调查，再检查媒体处理服务如何读取用户提交的播放列表，并验证能否取得普通系统用户的访问凭据。

**初始访问入口：** `http://graph.trytopwn.test/`。该公开站点按 Host 选择应用，因此先将 `graph.trytopwn.test` 映射到靶机 IP。

从公开首页进入员工门户。门户主机名可从页面链接中发现；随后查看门户加载的前端脚本，确认后续服务地址。只在发现后再配置相应名称，不要预先添加尚未发现的主机名。本题不依赖其他 Challenge 的完成记录或已有管理会话。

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
  检查媒体上传与播放列表处理功能。关注 媒体转换服务读取 HLS 播放列表时启用的协议，以及 concat/subfile 组合是否能访问预期目录之外的本地文件。
~~~
