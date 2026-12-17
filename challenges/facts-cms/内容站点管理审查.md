---
category: Web Security
tags:
  - Mass Assignment
summary: 内容团队通过站点后台维护文章与用户资料。请检查普通账户是否能影响超出自身权限范围的管理设置。
level: easy
lab: facts
---

Facts 是一个面向读者的知识网站。内容团队通过站点后台维护文章、用户资料和日常运营设置。请从公开站点开始，检查普通读者账户与站点管理资源之间的访问边界，并取得站点管理阶段的标记。

**访问入口：** `http://<靶机IP>:80/`

~~~quiz
title: 站点管理配置访问标记
kind: flag
prompt: |
  提交通过站点账户资料管理流程取得的完整 Flag。
answer: "TTP{v3k7m2q6r5x4n2pa}"
match: trim
hint: |
  观察账户资料更新请求中由客户端提交的属性，核对服务端是否只允许修改当前用户有权管理的字段。
~~~
