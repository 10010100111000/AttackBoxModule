---
category: Linux Privilege Escalation
tags:
  - Sudo
summary: Skytrain Inc 的票据审核工具由一名开发人员维护。它每天都在处理内部票据，却很少有人检查它实际获得了哪些权限。
level: medium
lab: bountyhunter
---

**内部工单：Skytrain Inc**

财务部门最近抱怨，票据审核工具偶尔会把一些奇怪的文件判定为有效票据。开发团队说这是“格式兼容问题”，并建议先不要动它。

你被安排协助调查。工单附带了一台服务器的地址，以及一份待审核的旧票据。

**访问入口：** `http://<靶机IP>:80/`

~~~quiz
title: Skytrain Ticket Validation
kind: flag
prompt: |
  提交本题对应的完整 Root Flag。
answer: "TTP{bountyhunter_root_default}"
match: trim
hint: |
  关注票据验证器如何处理编号与金额，以及它在执行审核时使用的系统权限。
~~~
