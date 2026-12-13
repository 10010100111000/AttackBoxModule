---
category: Web Security
tags:
  - SQLi
  - SSTI
  - Password Cracking
  - Credential Reuse
summary: "玩家想用同一个账户浏览游戏资讯、参与社区讨论。"
level: medium
lab: goodgames
---

# 玩家社区

GoodGames 把游戏资讯和玩家社区放在同一个门户里。会员可以登录、参与讨论，也可以更新自己的资料。

网站使用 HTTP，端口为 `5000`。

~~~quiz
title: 登录表单的提交地址
kind: question
prompt: |
  社区登录表单提交到哪个 URL 路径？保留开头的斜杠。
answer: "/login"
match: trim
hint: |
  登录页面的地址和表单提交地址可以不同。只填后者的路径部分。
~~~

~~~quiz
title: 查询结果的合并
kind: question
prompt: |
  SQL 中，哪个集合运算符将两个查询结果按行合并，并默认去除重复行？请用大写字母作答。
answer: "UNION"
match: trim
hint: |
  按行合并结果与按关联条件拼接两张表的列是两种不同的操作。
~~~

~~~quiz
title: 个人资料服务的系统账户
kind: question
prompt: |
  处理个人资料页面的服务进程属于哪个 Linux 账户？
answer: "augustus"
match: trim
hint: |
  个人资料上的显示名属于社区用户，此处询问的是操作系统账户。
~~~

~~~quiz
title: 最终提交 · 社区网站服务账户
kind: flag
prompt: |
  提交运行社区网站的服务账户所对应的完整 Flag。
answer: "TTP{xzwq356ff42cladb}"
match: trim
hint: |
  社区管理员是网站角色，本题要求的是运行网站的服务账户所对应的 Flag。
~~~
