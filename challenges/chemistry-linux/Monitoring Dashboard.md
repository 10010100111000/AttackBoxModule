---
category: Linux Privilege Escalation
tags:
  - Eval Injection
  - Path Traversal
  - SSH
summary: Chemistry 平台用于处理结构数据并支持日常业务运行，主机权限边界需要独立评估。
level: easy
lab: chemistry
---

Chemistry 平台用于处理晶体结构数据，并为业务团队提供日常运维支持。请从平台提供的目标开始，独立完成必要的侦察与利用，最终取得目标系统的最高权限。

~~~quiz
title: 主机普通用户的访问标记
kind: flag
prompt: |
  请提交通过本题取得的普通用户权限下可读取的完整 Flag。
answer: "TTP{zjwn4c7n6jic7uk2}"
hint: |
  从目标系统的业务入口与服务行为开始，确认应用运行身份以及该身份能够访问的资源范围。
match: trim
~~~

~~~quiz
title: 系统最高权限的访问标记
kind: flag
prompt: |
  请提交目标系统最高权限下取得的完整 Flag。
answer: "TTP{4wits3fcdmie46uh}"
hint: |
  检查主机内部服务的访问边界，确认文件访问行为是否受到预期目录范围的限制。
match: trim
~~~
