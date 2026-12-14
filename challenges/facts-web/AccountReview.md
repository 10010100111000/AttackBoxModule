---
category: Linux Fundamentals
tags:
  - Mass Assignment
  - Password Cracking
  - Credential Reuse
  - SSH
summary: "Facts 的内容站点和主机账户需要完成一次权限审查。"
level: easy
lab: facts
---

Facts 是一个面向读者的知识网站。内容团队通过站点后台维护文章、用户资料与日常运营设置。请从公开站点开始，确认普通账户的访问范围，并完成主机侧普通用户阶段的验证。

**访问入口：** `http://<靶机IP>:80/`。站点可直接通过目标 IP 访问，无需 hosts 映射。

~~~quiz
title: 获取 Facts 站点管理阶段的 Flag
kind: flag
prompt: |
  提交站点管理阶段对应的完整 Flag。
answer: "TTP{v3k7m2q6r5x4n2pa}"
match: trim
~~~

~~~quiz
title: 确认账户身份属性
kind: question
prompt: |
  根据已完成的账户权限审查，提交决定账户业务身份的属性名。
answer: "role"
match: trim
~~~

~~~quiz
title: 识别站点文件存储接口
kind: question
prompt: |
  根据已完成的文件服务审查，提交该服务采用的接口标准名称。
answer: "S3"
match: trim
~~~

~~~quiz
title: 确认内部资料的存储分区
kind: question
prompt: |
  提交你在对象存储审查中确认的内部容器标识。
answer: "internal"
match: trim
~~~

~~~quiz
title: 确认 SSH 登录身份
kind: question
prompt: |
  提交你在主机侧访问验证中观察到的普通 Linux 账户名。
answer: "trivia"
match: trim
~~~

~~~quiz
title: 获取 Facts 主机用户阶段的 Flag
kind: flag
prompt: |
  提交主机普通用户阶段对应的完整 Flag。
answer: "TTP{m7rrvtli7lemsgj2}"
match: trim
~~~
