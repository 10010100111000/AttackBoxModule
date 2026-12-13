---
category: Linux Privilege Escalation
tags:
  - Password Cracking
  - SSH
  - Sudo
summary: "编辑负责发布趣味知识，运维人员负责照看整套出版系统。"
level: easy
lab: facts
---

# 网站运维

Facts 是一个分享趣味知识的网站。读者可以浏览文章、注册账户和编辑个人资料。编辑负责整理文章，管理站点内容。

~~~quiz
title: 内容管理后台
kind: flag
prompt: |
  提交内容管理后台中的完整 Flag。
answer: "TTP{v3k7m2q6r5x4n2pa}"
match: trim
~~~

~~~quiz
title: 主机普通用户
kind: flag
prompt: |
  提交主机上普通用户账户的完整 Flag。
answer: "TTP{m7rrvtli7lemsgj2}"
match: trim
~~~

~~~quiz
title: 文件读取权限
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
title: 最终提交 · Linux root 账户
kind: flag
prompt: |
  提交 Linux 主机上 `root` 账户的完整 Flag。
answer: "TTP{aveh3v5kt4iqqatx}"
match: trim
~~~
