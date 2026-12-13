---
category: Web Security
tags:
  - File Upload
summary: "编辑换了一张头像，个人主页也随之更新。"
level: medium
lab: usage
---

# 编辑头像

Daily Blogs 的读者可以申请找回账户，编辑则在后台维护自己的个人资料和博客内容。

请在 `hosts` 中将 `usage.trytopwn.test` 指向靶机 IP，然后打开 `http://usage.trytopwn.test/`。

```quiz
title: 博客服务账户
kind: flag
prompt: |
  提交运行 Daily Blogs 的服务账户的完整 Flag。
answer: "TTP{ylvdllgpxmtr72a5}"
match: trim
```
