---
category: Linux Privilege Escalation
level: easy
lab: cctv
summary: SecureVision 的监控系统尚未完成迁移。检查旧系统的业务数据、维护通信与摄像头管理服务，恢复控制室的最终访问权限。
tags:
  - Web
  - Web Security
  - Linux Fundamentals
  - Linux Privilege Escalation
  - Network Services
---

SecureVision 正在整合分散的摄像头监控服务。旧控制室仍然在线，部分维护流程也尚未停用。运营团队需要完成迁移前的最后一次安全检查。

从公开网站进入监控平台，调查仍在运行的服务，并找回控制室中受保护的记录。请先将靶机 IP 映射到本机 hosts 文件中的 `cctv.ttp`，再访问网站。

~~~quiz
title: 归档监控记录
kind: flag
prompt: 提交从监控数据库遗留记录中取得的完整 Flag。
answer: "TTP{cctv_web_monitor_notes_8e4d6f2a}"
hint: |
  检查监控系统保存的业务记录，不要只依赖默认列表。
match: trim
~~~

~~~quiz
title: 员工账户文件
kind: flag
prompt: 提交从 SecureVision 员工账户中取得的完整 Flag。
answer: "TTP{cctv_sa_mark_user_39a7b5c1}"
hint: |
  维护终端的周期性通信与员工账户之间存在联系。
match: trim
~~~

~~~quiz
title: 控制室系统文件
kind: flag
prompt: 提交从摄像头管理服务的高权限执行环境中取得的完整 Flag。
answer: "TTP{cctv_motion_root_6d2f9a41}"
hint: |
  检查摄像头管理界面的配置流程，以及服务端实际处理配置值的方式。
match: trim
~~~
