---
category: Linux Privilege Escalation
tags:
  - HTTP Host Header
  - Web Cache Poisoning
  - Credential Reuse
  - SSH
  - Sudo
  - Password Cracking
  - Python
summary: "员工找回账户后，支持团队还需要完成内部复核。"
level: medium
lab: forgot
---

# 支持系统运维

员工忘记密码或遇到登录问题时，可以在 Forgot Helpdesk 申请重置密码，也可以提交工单请支持团队处理。

访问入口为 `http://forgot.trytopwn.test/`。请在本机 `hosts` 文件中将该域名映射到靶机 IP。

~~~quiz
title: 管理员工单中的内部审阅标记
kind: flag
prompt: |
  请提交从管理员工单内部审阅信息中取得的完整 Flag。
answer: "TTP{q7m4n2v8c5p3x6kd}"
match: trim
hint: |
  完成 Web 阶段后，检查管理员工单中面向内部人员的备注信息。
~~~

~~~quiz
title: 员工 Diego 的个人文件
kind: flag
prompt: |
  请提交 Diego 账户个人目录中 `user.txt` 文件保存的完整内容。
answer: "TTP{d76xr4m2k3uzddvj}"
match: trim
hint: |
  从支持门户的账户恢复与管理员工单流程开始，留意访客能够观察到的响应和员工账户信息。
~~~

~~~quiz
title: 最终提交 · 系统管理员的个人文件
kind: flag
prompt: |
  请提交系统管理员个人目录中 `root.txt` 文件保存的完整内容。
answer: "TTP{3k0pe5iqnm8mxv1a}"
match: trim
hint: |
  取得 Diego 的访问权限后，检查其 sudo 授权范围，以及被授权工具如何解析和处理用户提交的数据。
~~~
