---
category: Linux Privilege Escalation
tags:
  - CSRF
  - OAuth
  - SSH
  - Command Injection
summary: "成员登录、账户关联和站内留言，都依赖社区日常运行的几项服务。"
level: hard
lab: oouch
---

# 社区系统维护

Oouch 是一个社区网站。成员可以给已有账户关联外部身份，也可以通过站内表单给管理员留言。

~~~quiz
title: 社区管理员资料
kind: flag
prompt: |
  提交社区管理员资料区中显示的完整 Flag。
answer: "TTP{2b5d7f901a3c6e8f}"
match: trim
hint: |
  提交社区资料区中的 Flag。管理员的显示名称并非提交内容。
~~~

~~~quiz
title: 主机普通用户
kind: flag
prompt: |
  提交主机上普通用户账户的完整 Flag。
answer: "TTP{4d6f8a0c2e5b7d91}"
match: trim
~~~

~~~quiz
title: 最终提交 · Linux root 账户
kind: flag
prompt: |
  提交 Linux 主机上 `root` 账户的完整 Flag。
answer: "TTP{6f8a0c2e4b7d9f13}"
match: trim
~~~
