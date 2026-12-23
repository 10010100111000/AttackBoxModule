---
category: Web Security
level: easy
lab: htb-cozyhosting
summary: Cozy Hosting 的客户网站与运维工作区近期出现异常。请调查公开站点能够暴露的信息，并提交工作区中实际记录的核验标记。
tags:
  - Session Hijacking
---

Cozy Hosting 正在进行一次常规服务核查。请从公开网站开始，检查哪些信息本应只对内部人员开放，并验证运维工作区中记录的核验标记。

~~~quiz
title: 管理会话对应的账户
kind: question
prompt: |
  在公开的会话清单中，能够访问管理工作区的会话对应哪个账户？
answer: "kanderson"
match: trim
hint: |
  对比会话清单中的主体名称，留意并非未认证请求的那条记录。
~~~

~~~quiz
title: 后台维护说明中的核验标记
kind: flag
prompt: |
  进入运维工作区后，提交后台维护说明中记录的完整核验标记。
answer: "TTP{cozyweb4r7m2q5xk}"
match: trim
hint: |
  阅读维护表单上方的说明信息，留意其中的核验标记。
~~~
