---
category: Linux Privilege Escalation
summary: "社区图片画廊与内部运营服务共享同一台主机，请检查它们的访问边界。"
level: medium
lab: forge
tags:
  - SSRF
  - FTP
  - SSH
  - Sudo
---

Forge 是一个社区图片画廊，支持本地上传和远程图片导入。请从平台提供的目标开始进行安全评估，检查应用与主机维护功能之间的访问控制，最终取得目标系统的 root 权限。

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
hint: 留意内部运营业务能够访问的文件资料。
~~~

~~~quiz
title: 主机用户记录
kind: flag
prompt: |
  提交主机普通用户持有的完整 Flag。
answer: "TTP{cccccccccccccccc}"
match: trim
hint: 关注业务资料与主机账户之间可能存在的关联。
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
