---
category: Linux Privilege Escalation
tags:
  - Sandbox Escape
  - Password Cracking
  - Credential Reuse
  - SSH
  - Sudo
  - Path Traversal
summary: "Code 平台承担程序运行与数据备份任务，请评估目标主机的权限边界。"
level: easy
lab: code
---

Code 平台提供程序执行与数据备份服务。请从目标初始状态开始，完成必要的侦察与安全评估，最终取得主机 root 用户的 Flag。

~~~quiz
title: 编辑器执行环境的访问标记
kind: flag
prompt: |
  请提交在线编辑器执行环境能够读取的完整 Flag。
answer: "TTP{gsscvayhx3r4fhmk}"
hint: |
  从目标公开业务及其执行环境能够访问的资源开始调查。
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
