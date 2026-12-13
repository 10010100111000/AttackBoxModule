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
  提交管理员在工单内部审阅记录中留下的完整 Flag。
answer: "TTP{q7m4n2v8c5p3x6kd}"
match: trim
hint: |
  客户看到的是工单回复，支持团队另有内部备注。
~~~

~~~quiz
title: 员工 Diego 的个人文件
kind: flag
prompt: |
  提交 Diego 主目录中 `user.txt` 的完整内容。
answer: "TTP{d76xr4m2k3uzddvj}"
match: trim
~~~

~~~quiz
title: 最终提交 · Linux root 账户
kind: flag
prompt: |
  提交 `root` 账户主目录中 `root.txt` 的完整内容。
answer: "TTP{3k0pe5iqnm8mxv1a}"
match: trim
~~~
