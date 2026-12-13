---
category: Linux Privilege Escalation
tags:
  - Password Cracking
  - SSH
  - Sudo
summary: Facts 的内容团队和运维团队共用一台主机。两组权限是否分开？
level: easy
lab: facts
---

Facts 的编辑维护文章和会员资料，运维人员负责站点所在的主机。请评估两组人员的访问范围，分别提交站点管理、普通用户和系统管理员的 Flag。

~~~quiz
title: 知识网站管理区
kind: flag
prompt: |
  请提交 Facts 内容管理后台中保存的完整 Flag。
answer: "TTP{v3k7m2q6r5x4n2pa}"
match: trim
~~~

~~~quiz
title: 知识网站的主机用户
kind: flag
prompt: |
  请提交 Facts 服务器上普通系统用户持有的完整 Flag。此项与站点管理资料中的标记分开判定。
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
title: 知识网站的系统管理员
kind: flag
prompt: |
  请提交 Facts 服务器上系统管理员持有的完整 Flag。
answer: "TTP{aveh3v5kt4iqqatx}"
match: trim
~~~
