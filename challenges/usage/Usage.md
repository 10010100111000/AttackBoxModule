---
category: Linux Privilege Escalation
tags:
  - SQLi
  - File Upload
  - Sudo
summary: "读者的账户请求和日常站点维护，都由博客团队负责。"
level: hard
lab: usage
---

# 读者账户与博客维护

Daily Blogs 的读者可以申请找回账户，编辑则在后台维护自己的个人资料和博客内容。

```quiz
title: 博客服务账户
kind: flag
prompt: |
  提交运行 Daily Blogs 的服务账户的完整 Flag。
answer: "TTP{ylvdllgpxmtr72a5}"
match: trim
```

```quiz
title: 最终提交 · Linux root 账户
kind: flag
prompt: |
  提交 Linux 主机上 `root` 账户的完整 Flag。
answer: "TTP{xwzjtwluo47hecaf}"
match: trim
```
