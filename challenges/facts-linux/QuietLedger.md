---
category: Linux Privilege Escalation
tags:
  - Password Cracking
  - SSH
  - Sudo
summary: "知识网站的日常维护由谁负责？"
level: easy
lab: facts
---

# 网站运维

Facts 的读者可以浏览知识文章，也可以注册账户维护个人资料。编辑在后台管理文章和站点设置。

访问入口为 `http://facts.trytopwn.test/`。请在本机 `hosts` 文件中将该域名映射到靶机 IP。

~~~quiz
title: 站点管理区
kind: flag
prompt: |
  提交站点管理区中的完整 Flag。
answer: "TTP{v3k7m2q6r5x4n2pa}"
match: trim
~~~

~~~quiz
title: 普通用户
kind: flag
prompt: |
  提交普通用户持有的完整 Flag。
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
title: 最终提交 · 系统管理员
kind: flag
prompt: |
  提交系统管理员持有的完整 Flag。
answer: "TTP{aveh3v5kt4iqqatx}"
match: trim
~~~
