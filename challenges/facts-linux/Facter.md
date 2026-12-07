---
category: Linux Privilege Escalation
tags:
  - Password Cracking
  - SSH
  - Sudo
summary: 从一份遗留的运维资料开始，恢复主机访问并完成系统权限审计。
level: easy
lab: facts
---

上一阶段的调查已经确认，Facts 站点背后还有一台 Linux 主机需要进行独立审计。运维团队留下了一份加密的身份材料，但没有记录其使用口令。请恢复合法访问，验证普通用户能够读取的资料，并继续检查该账户被授予的系统管理权限。

访问入口：http://靶机IP/

~~~quiz
title: 获取 Facts 主机普通用户的 Flag
kind: flag
prompt: |
  建立普通用户立足点，提交该用户阶段的完整 Flag。
answer: "TTP{m7rrvtli7lemsgj2}"
match: trim
~~~

~~~quiz
title: 获取 Facts 主机系统管理员的 Flag
kind: flag
prompt: |
  从普通用户立足点出发，完成系统权限审计并提交管理员阶段的完整 Flag。
answer: "TTP{aveh3v5kt4iqqatx}"
match: trim
~~~
