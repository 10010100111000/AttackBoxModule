---
category: Linux Fundamentals
tags:
  - Credential Discovery
summary: 后台服务的运行配置可能包含跨服务使用的身份信息。
level: medium
lab: soulmate
---

# 服务身份资料审查

Soulmate 的后台服务需要维护独立的运行身份。请从靶机初始状态开始，调查服务配置与账户权限边界，确认其中是否保存可用于主机认证的身份信息。

~~~quiz
title: 文件门户管理区标记
kind: flag
prompt: |
  取得文件门户管理区访问能力后，提交其中保存的完整 Flag。
answer: "TTP{hxafczydee5rsvgd}"
match: trim
hint: |
  观察文件门户普通访问与管理操作的认证差异，比较服务器对会话和身份信息的验证方式。
~~~

~~~quiz
title: 社区应用执行标记
kind: flag
prompt: |
  通过文件管理功能影响社区应用的运行后，提交应用中保存的完整 Flag。
answer: "TTP{yrx2zzy32um3ibat}"
match: trim
hint: |
  比较文件门户中的可写资源与社区站点实际读取的内容，确认上传文件如何进入应用的处理流程。
~~~

~~~quiz
title: 服务身份资料标记
kind: flag
prompt: |
  提交在主机服务运行资料中发现的完整凭据 Flag。
answer: "TTP{elxwzxrwwkvpafjq}"
match: trim
hint: |
  检查主机服务的启动配置和文件权限，留意其中保存的认证信息及其使用范围。
~~~
