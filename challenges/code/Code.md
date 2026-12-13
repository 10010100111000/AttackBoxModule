---
category: Linux Privilege Escalation
tags:
  - Python
  - Info Disclosure
  - SSH
  - Sudo
  - Path Traversal
summary: "在线编辑器要同时照顾写代码的人和维护平台的人。"
level: easy
lab: code
---

# 编辑器与主机

Code 把 Python 编辑器搬到了浏览器里。访客可以直接运行程序，注册后还能保存代码，留到下次修改。

~~~quiz
title: 获取在线编辑器服务账户的 Flag
kind: flag
prompt: |
  提交 Code 在线编辑器运行账户持有的完整 Flag。
answer: "TTP{gsscvayhx3r4fhmk}"
match: trim
~~~

## 最终提交

~~~quiz
title: Linux root 账户
kind: flag
prompt: |
  提交 Linux 主机上 `root` 账户的完整 Flag。
answer: "TTP{c7ow6nftgyqsxhmw}"
match: trim
~~~
