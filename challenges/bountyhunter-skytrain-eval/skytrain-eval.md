---
category: Linux Privilege Escalation
tags:
  - XXE
  - Credential Reuse
  - SSH
  - Sudo
summary: Skytrain Inc 的票据审核工具由开发人员维护。请检查它处理票据内容时的输入边界与执行权限。
level: medium
lab: bountyhunter
---

**内部工单：Skytrain Inc**

财务部门最近抱怨，票据审核工具偶尔会把一些奇怪的文件判定为有效票据。开发团队说这是“格式兼容问题”，并建议先不要动它。

你被安排协助调查。工单附带了一台服务器的地址，以及一份待审核的旧票据。

这份工单没有附带账户或处理记录。你需要自行了解目标主机的现状，再判断票据审核工具是否值得信任。

~~~quiz
title: development 用户 Flag
kind: flag
prompt: |
  取得 development 用户主目录中的完整 User Flag。
answer: "TTP{bountyhunter_user_default}"
match: trim
hint: |
  在审查票据验证工具之前，先完成报告门户的安全检查，并确认应用配置中的凭据是否也被主机账户使用。
~~~

~~~quiz
title: 获取 Root Flag
kind: flag
prompt: |
  独立完成公开入口到 development 用户的前置路径，再利用票据验证程序的权限问题取得容器 root，并提交完整 Root Flag。
answer: "TTP{bountyhunter_root_default}"
match: trim
hint: |
  登录 development 后查看本地工单、sudo 授权和票据验证程序。比较程序检查的编号前缀与随后交给表达式求值的完整内容。
~~~
