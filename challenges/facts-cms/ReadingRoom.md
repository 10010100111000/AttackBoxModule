---
category: Web Security
tags:
  - Mass Assignment
summary: "内容团队正在审查站点管理资源的访问边界。"
level: easy
lab: facts
---

Facts 是一个面向读者的知识网站。内容团队通过站点后台维护文章、用户资料和日常运营设置。请从公开站点开始，检查普通读者账户与站点管理资源之间的访问边界，并提交本阶段的验证结果。

**访问入口：** `http://<靶机IP>:80/`。站点可直接通过目标 IP 访问，无需 hosts 映射。

网站使用 HTTP，端口为 `80`。

~~~quiz
title: 获取 Facts 站点管理阶段的 Flag
kind: flag
prompt: |
  提交站点管理阶段对应的完整 Flag。
answer: "TTP{v3k7m2q6r5x4n2pa}"
match: trim
~~~
