---
category: Linux Privilege Escalation
tags:
  - HTTP Host Header
  - Web Cache Deception
  - Credential Reuse
  - SSH
  - Sudo
  - Python
summary: Forgot 的安全审查工具会处理员工提交的分析理由，并以受限的管理权限运行；输入处理与权限边界需要一并核查。
level: medium
lab: forgot
---

Forgot Helpdesk 使用自动化流程处理密码恢复、管理员工单和内部安全审查。请从靶机初始状态开始，沿着支持门户、员工账户和主机安全审查工具完成完整评估。

**访问入口：** `http://<靶机 IP>:80/`。Varnish 与 Flask 接受直接 IP 访问，无需配置 hosts 或额外域名。账户恢复链接会使用请求中的 Host 信息；请从公开支持门户开始调查。

取得员工 Diego 的主机访问权限后，继续检查其可调用的管理工具及工具处理分析数据的方式，最终取得Root 权限。

依次完成以下三个阶段，并提交对应的 Flag。

~~~quiz
title: 管理员工单中的内部审阅标记
kind: flag
prompt: |
  请提交从管理员工单内部审阅信息中取得的完整 Flag。
answer: "TTP{q7m4n2v8c5p3x6kd}"
match: trim
hint: |
  完成 Web 阶段后，检查管理员工单中面向内部人员的备注信息。
~~~

~~~quiz
title: 员工 Diego 的个人文件
kind: flag
prompt: |
  请提交 Diego 账户个人目录中 `user.txt` 文件保存的完整内容。
answer: "TTP{d76xr4m2k3uzddvj}"
match: trim
hint: |
  检查泄露的管理员工单中与基础设施维护相关的账户资料，确认其中的凭据是否可用于 SSH 登录。
~~~

~~~quiz
title: 系统管理员的个人文件
kind: flag
prompt: |
  请提交系统管理员个人目录中 `root.txt` 文件保存的完整内容。
answer: "TTP{3k0pe5iqnm8mxv1a}"
match: trim
hint: |
  取得 Diego 的访问权限后，检查其 sudo 授权范围，以及被授权工具如何解析和处理用户提交的数据。
~~~
