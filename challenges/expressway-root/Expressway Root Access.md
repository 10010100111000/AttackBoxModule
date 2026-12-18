---
category: Linux Privilege Escalation
tags:
  - Password Cracking
  - Credential Reuse
  - SSH
  - Sudo
summary: 远程接入主机的身份验证与本地权限策略都需要接受一次完整安全评估。
level: easy
lab: expressway
---

Expressway 主机为远程接入和本地运维提供服务。请从初始目标开始进行完整安全评估，最终取得目标系统的 root 权限。

~~~quiz
title: 普通系统用户的访问标记
kind: flag
prompt: |
  提交通过远程访问取得的普通系统用户所持有的完整 User Flag。
answer: "TTP{h26ibitfcz26y2np}"
hint: 从远程接入服务的身份验证交换中收集信息，确认是否能够恢复普通账户的登录凭据。
match: trim
~~~

~~~quiz
title: root 用户的系统访问标记
kind: flag
prompt: |
  取得目标系统 root 权限后，提交完整 Root Flag。
answer: "TTP{bduc3ysepy6mnxdw}"
hint: 检查 sudo 对目标主机身份的判断，以及不同执行选项对权限策略的影响。
match: trim
~~~
