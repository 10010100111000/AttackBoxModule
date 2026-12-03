---
summary: 从猫咪比赛网站的注册、投稿与管理员审核流程入手，完成 Web 利用并取得服务端权限。
level: medium
lab: cat
category: Web Security
tags:
  - Stored XSS
  - SQLi
  - SQLite
---

# Cat Contest

The Best Cat Competition 正在接受新的猫咪参赛作品。请注册账号、提交猫咪资料，并调查网站如何处理投稿与管理员审核。

**访问地址：** http://cat.trytopwn.test/

首次访问前，将靶机 IP 与 \`cat.trytopwn.test\` 添加到本机 hosts 文件。

## 任务

从公开网站与正常业务流程开始，调查投稿和审核功能，利用应用中的真实业务缺陷取得 Web 服务端命令执行，并提交 Web Flag。

~~~quiz
title: Competition Web Flag
kind: flag
prompt: |
  从公开比赛网站开始，完成管理员审核与 Web 服务端利用，提交 Web Flag。
answer: "TTP{cat_web_placeholder}"
match: trim
~~~
