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

上一阶段的调查已经确认，Facts 站点背后还有一台 Linux 主机需要进行独立审计。运维团队留下了一份加密的身份材料，但没有记录其使用口令。请恢复合法访问，验证普通用户能够读取的资料，并继续检查该账户被授予的系统管理权限。

访问入口：http://facts.trytopwn.test/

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
title: 识别免密授权的系统工具
kind: question
prompt: |
  提交该账户在系统特权执行策略中获准调用的程序路径。
answer: "/usr/bin/facter"
match: trim
~~~

~~~quiz
title: 识别 Facter 扩展机制
kind: question
prompt: |
  提交你在该系统工具中确认的扩展机制名称。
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
