---
summary: 从 Dog Blog 的公开部署信息恢复普通 Linux 账户访问，验证网站服务与主机账户之间的凭据边界。
level: easy
lab: dog
---

# User Access

请从全新靶机实例开始，不依赖其他 Challenge 的会话、Flag 或已取得的主机权限。从公开网站入口调查部署资料与账户信息，恢复可用于主机登录的凭据，并通过 SSH 取得普通 Linux 用户权限。

**访问入口：** `http://<靶机IP>:80/`。

~~~quiz
title: User Flag
kind: flag
prompt: |
  取得目标 Linux 普通用户权限，提交该用户主目录中的 `user.txt` 完整 Flag。
answer: "TTP{lpbakw25gsygmukl}"
match: trim
hint: 注意网站配置、历史部署资料与主机账户之间是否复用了同一组凭据。
~~~
