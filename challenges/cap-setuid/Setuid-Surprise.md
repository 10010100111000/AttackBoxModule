---
category: Linux Privilege Escalation
tags:
  - IDOR
  - PCAP Analysis
  - Credential Reuse
  - FTP
  - SSH
  - Capabilities
summary: 一台网络监控主机保存着历史流量和日常维护工具。一次普通的值班检查，可能会让你看到它不为访客准备的另一面。
level: easy
lab: cap
---

**交接便笺**

“仪表板可以正常抓包，文件也能下载。服务器上的其他东西应该不用管。”

这是前任管理员留给你的全部说明。

你接手的是一台用于网络监控的主机。交接资料只有寥寥数行，无法说明这台机器的完整用途。

请从平台提供的目标开始，独立完成主机安全评估，并取得目标系统的 root 权限。


~~~quiz
title: 获取 Nathan 的 User Flag
kind: flag
prompt: |
  取得 Nathan 用户的完整 User Flag 并提交。
answer: "TTP{ocg7a5dd5zdd7hnq}"
match: trim
hint: |
  留意历史网络快照的归属与实际可访问范围，并检查其中记录的通信内容。
~~~

~~~quiz
title: Python 解释器的身份切换权限
kind: question
prompt: |
  能够允许进程设置自身 UID 的 Linux capability 名称是什么？
answer: "cap_setuid"
match: trim
hint: |
  检查系统中可执行文件的 capability 列表，留意与进程身份变更有关的权限项。
~~~

~~~quiz
title: root 用户的系统访问标记
kind: flag
prompt: |
  取得目标主机 root 权限，并提交对应的完整系统访问标记。
answer: "TTP{ki5nhkgxjbsvxm7m}"
match: trim
hint: |
  确认获得的 capability 如何影响 Python 进程的 UID，再验证权限变化后的实际身份。
~~~
