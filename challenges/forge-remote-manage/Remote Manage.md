---
category: Linux Privilege Escalation
summary: "普通用户获准参与远程维护，其操作是否始终保持在授权范围内？"
level: medium
lab: forge
tags:
  - SSRF
  - FTP
  - SSH
  - Sudo
---

Forge 的主机维护程序由具备更高权限的账户运行。请从平台提供的目标开始调查，检查普通用户可调用的维护功能及其异常处理方式，最终验证 root 用户的权限边界。

~~~quiz
title: 内部运营记录
kind: flag
prompt: |
  提交内部管理门户公告中显示的完整 Flag。
answer: "TTP{aaaaaaaaaaaaaaaa}"
match: trim
hint: 比较公开业务与内部资源的访问范围。
~~~

~~~quiz
title: 文件资料记录
kind: flag
prompt: |
  提交内部文件服务中保存的完整 Flag。
answer: "TTP{bbbbbbbbbbbbbbbb}"
match: trim
hint: 检查内部导入功能能够访问的文件资料。
~~~

~~~quiz
title: 主机用户记录
kind: flag
prompt: |
  提交主机普通用户持有的完整 Flag。
answer: "TTP{cccccccccccccccc}"
match: trim
hint: 关注文件资料与 SSH 身份验证材料之间的关联。
~~~

~~~quiz
title: 主机权限记录
kind: flag
prompt: |
  提交目标系统 root 用户持有的完整 Flag。
answer: "TTP{dddddddddddddddd}"
match: trim
hint: 检查维护程序在异常情况下的执行权限。
~~~
