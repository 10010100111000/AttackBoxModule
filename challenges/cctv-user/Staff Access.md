---
category: Linux Fundamentals
level: easy
lab: cctv
summary: SecureVision 的旧监控系统仍保留一套周期性维护流程。调查这套流程，找回仍在使用的员工账户。
tags:
  - PCAP Analysis
  - Credential Reuse
  - SQLi
  - Password Cracking
  - SSH
---

SecureVision 正在迁移摄像头监控系统。旧维护流程仍会定期执行状态检查，运营团队需要确认这套流程使用的员工账户。

从公开网站进入监控平台，并调查主机上的服务与维护活动。请先将靶机 IP 映射到本机 hosts 文件中的 `cctv.ttp`，再访问网站。

~~~quiz
title: mark 的 SSH 密码
kind: question
prompt: 从 ZoneMinder 用户记录中恢复的 mark 密码是什么？
answer: "opensesame"
hint: |
  识别密码哈希的类型，再使用离线字典检查常见弱口令。
match: trim
~~~

~~~quiz
title: 维护服务账户
kind: question
prompt: 内部维护通信使用哪个账户进行身份验证？
answer: "sa_mark"
hint: |
  维护日志记录了成功执行的操作，但没有记录认证过程中的全部内容。
match: trim
~~~

~~~quiz
title: 员工账户文件
kind: flag
prompt: 提交从 SecureVision 员工账户中取得的完整 Flag。
answer: "TTP{cctv_sa_mark_user_39a7b5c1}"
hint: |
  员工主目录中的内部通知说明了旧监控系统的迁移背景。
match: trim
~~~
