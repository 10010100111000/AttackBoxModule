---
category: Web Security
tags:
  - Path Traversal
  - File Upload
  - Password Cracking
  - Credential Reuse
summary: Heal 将简历编辑与反馈问卷放在同一套业务平台中。检查导出文件和后台扩展管理之间的数据与账户边界。
level: medium
lab: heal
---

# Resume Builder

Heal 提供在线简历编辑和反馈问卷服务。维护人员希望了解导出文件与后台扩展管理的安全边界。

从 `http://heal.ttp` 开始，将域名映射到目标地址。使用普通账户完成一次简历导出，检查平台处理导出文件的方式，并完成 Web 目标。

~~~quiz
title: 平台应用执行权限
kind: flag
prompt: |
  提交从平台应用服务器中取得的完整 Flag。
answer: "TTP{m7q2v5k3n6x4p2ra}"
hint: |
  先按正常流程注册账户并导出简历，再观察浏览器请求中下载接口如何处理客户端提供的文件名。平台还提供问卷管理服务，检查恢复的账户资料是否也被该后台接受。
match: trim
~~~
