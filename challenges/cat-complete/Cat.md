---
category: Linux Privilege Escalation
tags:
  - XSS
  - SQLi
  - SSH
  - Credential Reuse
summary: 猫咪投稿平台由员工维护，评委审核和内部项目协作都依赖同一台主机。
level: hard
lab: cat
---

The Best Cat Competition 通过会员投稿征集猫咪作品。参赛者可以注册账户、上传照片并填写资料，评委会在后台查看作品并决定是否接受。比赛团队还使用同一台主机维护员工账户和内部项目。

请从全新靶机实例开始，不依赖其他 Challenge 的会话、Flag 或已取得的主机权限。沿着真实业务和主机维护流程完成评估：先检查投稿与评审环节，再调查员工账户和内部项目审阅服务，最终验证系统管理员权限。

**访问入口：** `http://<靶机IP>:80/`。初始访问不需要 hosts 映射。

按顺序提交以下三项目标文件的完整内容：

~~~quiz
title: 比赛网站的服务器文件
kind: flag
prompt: |
  请提交比赛网站服务器上 `web.txt` 文件保存的完整内容。
answer: "TTP{zdoqnd5u67fgsr2q}"
match: trim
hint: |
  从普通会员注册和猫咪投稿开始，观察评委如何查看作品，以及接受投稿时服务端如何处理提交的资料。
~~~

~~~quiz
title: 员工 Axel 的个人文件
kind: flag
prompt: |
  请提交主机用户 Axel 个人目录中 `user.txt` 文件保存的完整内容。
answer: "TTP{55k3a2mg5vpikime}"
match: trim
hint: |
  网站阶段之后，继续调查主机上的员工身份与运行记录，区分应用服务账户和个人账户。
~~~

~~~quiz
title: 比赛主机的系统管理员文件
kind: flag
prompt: |
  请提交系统管理员个人目录中 `root.txt` 文件保存的完整内容。
answer: "TTP{43ivlruzw2q2m6uw}"
match: trim
hint: |
  取得员工账户后，检查其可访问的内部项目审阅流程，以及该流程与系统管理权限之间的关系。
~~~
