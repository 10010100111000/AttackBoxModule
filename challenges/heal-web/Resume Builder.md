---
category: Web Security
tags:
  - Path Traversal
  - Password Cracking
  - Credential Reuse
summary: 在线简历与反馈调查平台提供了正常的文件导出功能；检查这条业务流程是否越过预期的文件访问边界。
level: medium
lab: heal
---

Heal 提供在线简历编辑与反馈调查服务。导出按钮看起来很普通，真正值得留意的是：服务器最终把什么内容交给了请求者。

从 `http://heal.ttp` 进入，并按目标地址配置必要的主机名映射。像普通用户一样使用平台，检查导出流程是否只交付了预期文件，并取得目标 Flag。

~~~quiz
title: 应用服务端执行权限
kind: flag
prompt: |
  提交在应用服务端取得执行权限后读取到的完整 Flag。
hint: 前端公开资源会暴露它实际依赖的服务。完成正常简历导出后，留意浏览器发出的下载请求，以及服务器返回的内容是否局限于导出文件。
answer: "TTP{m7q2v5k3n6x4p2ra}"
match: trim
~~~
