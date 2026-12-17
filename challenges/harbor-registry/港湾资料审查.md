---
category: Web Security
tags:
  - XSS
summary: 社区资料登记和编辑审核同时面向访客开放，请检查异常响应与编辑会话之间的信任边界。
level: medium
lab: django-debug-xss
---

Harbor Registry 是一个社区成员资料平台。访客可以登记公开资料，也可以向编辑部提交页面链接。请从公开网站开始，评估资料登记和编辑审核流程中的安全边界，最终取得编辑部权限下可读取的完整 Flag。

**访问入口：** `http://<靶机 IP>:8000/`

~~~quiz
title: 编辑审核流程的访问标记
kind: flag
prompt: |
  请提交通过编辑审核流程取得的完整 Flag。
answer: "TTP{h3e54cpfnybnemfn}"
hint: |
  留意资料注册请求在异常情况下的响应，并观察公开资料页面与编辑审核流程之间的访问边界。
match: trim
~~~
