---
category: Linux Privilege Escalation
tags:
  - Sudo
  - Password Cracking
  - Credential Reuse
  - SSH
summary: "工作区里积攒了许多代码片段，平台需要定期为这些资料备份。"
level: easy
lab: codeparttwo
---

# 工作区备份

CodePartTwo 是一个在线 JavaScript 编辑器。开发者可以把代码片段保存在自己的工作区，下次登录时接着编辑。

~~~quiz
title: 代码运行账户
kind: flag
prompt: |
  提交负责运行 JavaScript 代码的服务账户的完整 Flag。
answer: "TTP{cxcqrb24cfk4jikh}"
match: trim
~~~

~~~quiz
title: 主机普通用户
kind: flag
prompt: |
  提交主机上普通用户账户的完整 Flag。
answer: "TTP{yjrylkugtt6nbb7o}"
match: trim
~~~

~~~quiz
title: 最终提交 · Linux root 账户
kind: flag
prompt: |
  提交 Linux 主机上 `root` 账户的完整 Flag。
answer: "TTP{adkhtqmgy7bfo3v7}"
match: trim
~~~
