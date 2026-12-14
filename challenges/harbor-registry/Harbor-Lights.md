---
summary: "社区资料登记和编辑审核同时面向访客开放，请核对两条流程的权限。"
level: medium
lab: django-debug-xss
---

Harbor Registry 为社区成员登记公开资料，也允许访客提交个人主页供编辑部审核。请从正常注册和投稿开始，核对资料处理与编辑工作会话之间的权限边界。

取得编辑部可访问的 Web Flag。本题考察网站阶段。

```quiz
title: 获取编辑部的 Web Flag
kind: flag
prompt: |
  提交编辑部可访问的完整 Web Flag。
answer: "TTP{h3e54cpfnybnemfn}"
match: trim
hint: 先比较首次注册与重复提交同一用户名时的响应；留意异常页面是否把输入内容带回 HTML，再观察编辑部如何处理访客提交的链接。
```
