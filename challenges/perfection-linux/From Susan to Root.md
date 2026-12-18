---
category: Linux Privilege Escalation
tags:
  - SSTI
  - Password Cracking
  - Credential Reuse
  - SSH
  - Sudo
summary: 一份本地账户迁移记录，可能隐藏着继续深入主机所需的线索。
level: easy
lab: perfection
---

# 从 Susan 到 Root

Perfection Learning Services 为学生提供成绩计算服务，相关业务运行在一台 Linux 主机上。请从公开服务开始，评估应用与主机账户之间的安全边界，完成对目标系统的安全审查。

~~~quiz
title: 普通 Linux 用户的 Flag
kind: flag
prompt: |
  取得目标主机普通账户的访问权限，并提交对应的 User Flag。
answer: "TTP{p4n6d2f7k3m5qvta}"
match: trim
hint: |
  先用正常成绩数据观察结果页面，再比较特殊输入对响应的影响。取得应用执行能力后，继续调查主机上与用户账户有关的文件和记录。
~~~

~~~quiz
title: Root Flag
kind: flag
prompt: |
  取得普通账户后，检查本地权限配置，确认是否能够越过既定权限边界并取得 Root Flag。
answer: "TTP{c5r7h2m4w6k3nqpa}"
match: trim
hint: |
  检查普通用户能够访问的本地资料和账户记录，留意其中是否存在与身份验证有关的线索。确认取得用户访问权限后，再评估该账户实际拥有的系统管理权限。
~~~
