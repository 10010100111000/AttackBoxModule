---
summary: 从猫咪比赛网站的公开业务开始，贯通管理员审核、员工账户与内部项目审阅流程。
level: hard
lab: cat
category: Web Security
tags:
  - Stored XSS
  - SQLi
  - SSH
---

# Cat

The Best Cat Competition 邀请你对其网站与内部开发流程进行安全评估。从公开注册和猫咪投稿开始，逐步调查管理员审核、员工账户和内部项目审阅服务。

**访问地址：** http://cat.trytopwn.test/

首次访问前，将靶机 IP 与 \`cat.trytopwn.test\` 添加到本机 hosts 文件。

## 任务

完成从公开 Web 应用到内部代码托管服务的完整攻击链，依次提交 Web、User 和 Root 三个 Flag。

~~~quiz
title: Cat — Web Flag
kind: flag
prompt: |
  完成公开网站的管理员审核与 Web 服务端利用，提交 Web Flag。
answer: "TTP{cat_web_placeholder}"
match: trim
~~~

~~~quiz
title: Cat — User Flag
kind: flag
prompt: |
  继续调查数据库凭据与 Apache 日志，取得员工 SSH 访问权限并提交 User Flag。
answer: "TTP{cat_user_placeholder}"
match: trim
~~~

~~~quiz
title: Cat — Root Flag
kind: flag
prompt: |
  完成内部 Gitea 项目审阅链，取得 root 权限并提交 Root Flag。
answer: "TTP{cat_root_placeholder}"
match: trim
~~~
