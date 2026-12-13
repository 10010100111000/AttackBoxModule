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

# 博客运营

Daily Blogs 的读者可以申请找回账户，编辑则在后台维护自己的个人资料和博客内容。

访问入口为 `http://usage.trytopwn.test/`。请在本机 `hosts` 文件中将该域名映射到靶机 IP。

```quiz
title: 网站运行账户
kind: flag
prompt: |
  提交网站运行账户持有的完整 Flag。
answer: "TTP{ylvdllgpxmtr72a5}"
match: trim
```

```quiz
title: 最终提交 · 系统管理员
kind: flag
prompt: |
  提交系统管理员持有的完整 Flag。
answer: "TTP{xwzjtwluo47hecaf}"
match: trim
```
