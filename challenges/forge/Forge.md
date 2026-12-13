---
category: Linux Privilege Escalation
tags:
  - SSRF
  - SSH
  - Sudo
summary: 社区图片画廊与内部运营服务共享同一台主机，请检查它们的访问边界。
level: medium
lab: forge
---

Forge 是一个社区图片画廊，支持本地上传和远程图片导入。请从公开站点的正常操作开始，审查社区业务与内部运营资源之间的权限边界。

本题包含内部管理门户、内部文件资料、主机普通用户和系统管理员四个目标，可以复用同一靶机的专项练习成果。

~~~quiz
title: 获取内部管理门户的 Flag
kind: flag
prompt: |
  提交内部管理门户中保存的完整 Flag。
answer: "TTP{aaaaaaaaaaaaaaaa}"
match: trim
hint: 比较公开业务与内部资源的访问范围。
~~~

~~~quiz
title: 获取内部文件资料中的 Flag
kind: flag
prompt: |
  提交内部文件资料中保存的完整 Flag。
answer: "TTP{bbbbbbbbbbbbbbbb}"
match: trim
hint: 留意运营业务的资料来源与可见范围。
~~~

~~~quiz
title: 画廊服务器的普通用户
kind: flag
prompt: |
  请提交 Forge 主机上普通用户持有的完整 Flag。
answer: "TTP{cccccccccccccccc}"
match: trim
hint: 区分业务资料访问与主机账户访问。
~~~

~~~quiz
title: 画廊服务器的系统管理员
kind: flag
prompt: |
  请提交 Forge 服务器上负责系统维护的管理员持有的完整 Flag，区别于画廊内部管理门户的标记。
answer: "TTP{dddddddddddddddd}"
match: trim
hint: 检查维护功能在正常和异常情况下的权限边界。
~~~
