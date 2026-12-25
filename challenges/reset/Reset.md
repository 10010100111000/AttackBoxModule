---
category: Linux Privilege Escalation
tags:
  - Web
  - Credential Disclosure
  - LFI
  - Log Poisoning
  - R-Services
  - Sudo
summary: Reset 是一台遗留的 Linux 运维节点。旧门户、远程信任配置和维护会话仍在工作，请从初始状态完成整条主机访问链。
level: easy
lab: reset
---

# Reset

Reset 的维护窗口早已结束，但这台节点仍在响应请求。遗留的管理门户和本地维护配置都没有经过清理；请从分配的初始实例开始，查清它们之间的关系，并完成主机接管。

~~~quiz
title: 管理面板中的维护参考记录
kind: flag
prompt: |
  提交成功进入管理面板后取得的完整维护参考标记。
answer: "TTP{reset_admin_dashboard_8b4f2d9a}"
match: trim
hint: |
  从管理门户开始，先取得管理面板的访问权限。
~~~

~~~quiz
title: sadm 用户的文件证明
kind: flag
prompt: |
  提交取得 sadm 用户立足点后读取的 user.txt 完整内容。
answer: "TTP{reset_sadm_user_6c91e3a7}"
match: trim
hint: |
  进入主机后，核对远程信任关系、用户会话和维护账户的可访问范围。
~~~

~~~quiz
title: Root 用户的系统证明
kind: flag
prompt: |
  提交取得 Root 权限后读取的完整 Root Flag。
answer: "TTP{reset_root_nano_4f8a2d6c}"
match: trim
hint: |
  检查维护账户留下的会话内容，以及该账户获准以更高权限运行的程序。
~~~
