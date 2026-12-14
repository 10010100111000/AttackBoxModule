---
category: Linux Privilege Escalation
tags:
  - Password Cracking
  - SSH
  - Sudo
summary: "一份遗留身份材料仍与主机账户相关联。请验证其使用边界，并完成系统权限审计。"
level: easy
lab: facts
---

请从全新靶机实例开始，独立从公开 Facts 站点完成账户权限审查、对象存储凭据发现和普通 SSH 用户访问，不依赖其他 Challenge 的会话、Flag 或已取得的主机权限。随后检查该账户获准执行的系统维护程序及其扩展加载边界。

**访问入口：** `http://<靶机IP>:80/`。站点可直接通过目标 IP 访问，无需 hosts 映射。

~~~quiz
title: 获取 Facts 站点管理阶段的 Flag
kind: flag
prompt: |
  提交站点管理阶段对应的完整 Flag。
answer: "TTP{v3k7m2q6r5x4n2pa}"
match: trim
~~~

~~~quiz
title: 获取 Facts 主机普通用户的 Flag
kind: flag
prompt: |
  提交主机普通用户阶段对应的完整 Flag。
answer: "TTP{m7rrvtli7lemsgj2}"
match: trim
~~~

~~~quiz
title: 理解 User Flag 文件的读取权限
kind: question
prompt: |
  对 mode 0644 的文件，既非属主也非属组的用户依靠哪一类权限位读取？
answer: "other"
match: trim
~~~

~~~quiz
title: 确认系统维护授权的程序
kind: question
prompt: |
  提交该账户在系统特权执行策略中获准调用的程序路径。
answer: "/usr/bin/facter"
match: trim
~~~

~~~quiz
title: 识别维护程序的扩展方式
kind: question
prompt: |
  根据已完成的维护程序审查，提交该程序允许加载自定义功能的机制名称。
answer: "custom facts"
match: trim
~~~

~~~quiz
title: 获取 Facts 主机系统管理员的 Flag
kind: flag
prompt: |
  提交系统最高权限阶段的完整 Flag。
answer: "TTP{aveh3v5kt4iqqatx}"
match: trim
~~~
