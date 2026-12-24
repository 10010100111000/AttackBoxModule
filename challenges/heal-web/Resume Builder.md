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

Heal 是一款在线简历编辑器。用户可以填写个人经历，再把简历导出为 PDF 或 PNG；站点还提供了一项反馈调查。产品看起来运转正常——至少在你开始留意它如何处理导出文件之前是这样。

先将 `heal.ttp` 映射到靶机地址，再从 `http://heal.ttp` 进入。注册一个普通账户，实际使用简历编辑和导出功能，检查这项服务是否只交付了本该属于你的内容。

~~~quiz
title: 应用服务端执行权限
kind: flag
prompt: |
  提交在应用服务端取得执行权限后读取到的完整 Flag。
hint: 前端公开资源会暴露它实际依赖的服务。完成正常简历导出后，留意浏览器发出的下载请求，以及服务器返回的内容是否局限于导出文件。
answer: "TTP{m7q2v5k3n6x4p2ra}"
match: trim
~~~
