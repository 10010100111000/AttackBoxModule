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

请从当前分配的靶机初始状态开始，自行侦察并完成 Facts 站点、普通主机用户与系统管理员三个阶段的完整评估。继续核对应用身份与主机账户之间的边界，验证普通用户的资料访问范围，并审查其承担的系统维护职责。题面不预先提供域名、端口清单或服务入口。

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
hint: |
  先确认文件权限为 0644，再按属主、属组和其他用户三组权限位判断当前账户使用哪一组。
~~~

~~~quiz
title: 确认系统维护授权的程序
kind: question
prompt: |
  提交该账户在系统特权执行策略中获准调用的程序路径。
answer: "/usr/bin/facter"
match: trim
hint: |
  检查当前用户的 sudo 授权列表，提交其中允许以更高权限运行的完整程序路径。
~~~

~~~quiz
title: 识别维护程序的扩展方式
kind: question
prompt: |
  根据已完成的维护程序审查，提交该程序允许加载自定义功能的机制名称。
answer: "custom facts"
match: trim
hint: |
  查看 Facter 的加载机制与扩展目录，确认它如何发现并执行自定义事实定义。
~~~

~~~quiz
title: 获取 Facts 主机系统管理员的 Flag
kind: flag
prompt: |
  提交系统最高权限阶段的完整 Flag。
answer: "TTP{aveh3v5kt4iqqatx}"
match: trim
~~~
