---
category: Linux Privilege Escalation
tags:
  - Mass Assignment
  - Password Cracking
  - Credential Reuse
  - SSH
  - Sudo
summary: Facts 主机承载内容管理与系统维护流程，相关账户和权限边界需要接受独立评估。
level: easy
lab: facts
---

Facts 主机承载着内容站点及其相关业务数据。请从目标初始状态开始进行完整安全评估，最终取得目标系统的 root 权限。

~~~quiz
title: 站点管理配置访问标记
kind: flag
prompt: |
  提交通过站点账户资料管理流程取得的完整 Flag。
answer: "TTP{v3k7m2q6r5x4n2pa}"
match: trim
hint: |
  检查账户资料更新前后的权限表现，确认普通账户能否影响站点管理资源。
~~~

~~~quiz
title: 普通系统用户访问标记
kind: flag
prompt: |
  提交主机普通系统用户阶段对应的完整 User Flag。
answer: "TTP{m7rrvtli7lemsgj2}"
match: trim
hint: |
  结合站点与对象存储中恢复的账户资料，验证其是否能够用于主机远程访问。
~~~

~~~quiz
title: 确认系统维护授权的程序
kind: question
prompt: |
  提交该账户在系统特权执行策略中获准调用的程序完整路径。
answer: "/usr/bin/facter"
match: trim
hint: |
  检查普通用户的 sudo 授权列表，记录允许以 root 身份执行的程序路径。
~~~

~~~quiz
title: 识别维护程序的扩展方式
kind: question
prompt: |
  Facter 通过哪种机制加载自定义事实定义？
answer: "custom facts"
match: trim
hint: |
  查看 Facter 的扩展机制说明或程序帮助，确认加载额外事实定义的功能名称。
~~~

~~~quiz
title: root 用户的系统访问标记
kind: flag
prompt: |
  取得目标主机 root 权限后，提交完整 Root Flag。
answer: "TTP{aveh3v5kt4iqqatx}"
match: trim
hint: |
  检查高权限 Facter 进程如何加载自定义事实，以及相关加载路径的权限边界。
~~~
