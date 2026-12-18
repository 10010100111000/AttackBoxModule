---
category: Linux Privilege Escalation
tags:
  - Sandbox Escape
  - Password Cracking
  - Credential Reuse
  - SSH
  - Sudo
  - Path Traversal
summary: "Code 平台允许用户编写、保存并运行 Python 程序。本次评估关注公开业务与主机维护边界。"
level: easy
lab: code
---

Code 平台提供在线 Python 编辑器，用户可以运行程序并保存作品。运营团队希望确认公开业务与主机维护流程的安全边界。

请从目标初始状态开始，自行完成必要的侦察与利用，最终取得主机 root 用户的 Flag。

~~~quiz
title: 编辑器执行环境的访问标记
kind: flag
prompt: |
  请提交在线编辑器执行环境能够读取的完整 Flag。
answer: "TTP{gsscvayhx3r4fhmk}"
hint: |
  从编辑器返回的程序输出入手，观察执行环境能够访问的资源边界。
match: trim
~~~

~~~quiz
title: root 用户的访问标记
kind: flag
prompt: |
  请提交目标主机 root 用户拥有的完整 Flag。
answer: "TTP{c7ow6nftgyqsxhmw}"
hint: |
  检查主机维护流程对备份目标路径的处理方式，以及它实际能够访问的目录范围。
match: trim
~~~
