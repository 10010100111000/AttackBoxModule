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

# 账户恢复与内部复核

员工忘记密码或遇到登录问题时，可以在 Forgot Helpdesk 申请重置密码，也可以提交工单请支持团队处理。

~~~quiz
title: 工单的内部审阅记录
kind: flag
prompt: |
  提交工单中管理员审阅记录里的完整 Flag。
answer: "TTP{q7m4n2v8c5p3x6kd}"
match: trim
hint: |
  注意区分客户可见的回复和支持团队的内部备注。
~~~

~~~quiz
title: 员工 Diego 的个人文件
kind: flag
prompt: |
  提交 Diego 主目录中 `user.txt` 的完整内容。
answer: "TTP{d76xr4m2k3uzddvj}"
match: trim
hint: |
  从支持门户的账户恢复与工单审阅流程开始，留意访客能够观察到的响应和员工账户信息。
~~~

~~~quiz
title: 最终提交 · Linux root 账户
kind: flag
prompt: |
  提交 `root` 账户主目录中 `root.txt` 的完整内容。
answer: "TTP{3k0pe5iqnm8mxv1a}"
match: trim
hint: |
  取得 Diego 的访问权限后，检查其 sudo 授权范围，以及被授权工具如何解析和处理用户提交的数据。
~~~
