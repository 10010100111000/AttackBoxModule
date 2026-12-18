---
category: Linux Fundamentals
tags:
  - Credential Reuse
  - SSH
summary: 业务服务使用的认证信息可能影响主机账户的访问边界。
level: easy
lab: soulmate
---

# 主机账户访问审查

Soulmate 的业务服务需要访问主机上的维护账户。请从靶机初始状态开始，调查服务凭据与主机账户之间的认证边界，并取得普通账户访问权限。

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

~~~quiz
title: 主机普通账户访问标记
kind: flag
prompt: |
  取得主机普通账户访问权限后，提交该账户的完整 Flag。
answer: "TTP{bajia2thwfgp473x}"
match: trim
hint: |
  比较发现的服务认证信息与主机账户认证方式，确认是否存在跨服务复用。
~~~
