---
category: Web Security
level: easy
lab: cctv
summary: SecureVision 正在迁移旧版监控平台。检查仍在运行的监控系统，找回一条迁移后仍留在数据库中的维护记录。
tags:
  - Web
  - Web Security
---

SecureVision 正在将摄像头监控业务迁移到新平台。迁移前，运营团队需要核对旧系统中保留的监控记录。

从公开网站进入员工使用的监控平台，检查其业务数据。请先将靶机 IP 映射到本机 hosts 文件中的 `cctv.ttp`，再访问网站。

~~~quiz
title: 监控平台版本
kind: question
prompt: 当前监控平台运行的 ZoneMinder 版本是什么？
answer: "1.37.63"
hint: |
  登录控制台后，查看应用界面公开显示的版本信息。
match: trim
~~~

~~~quiz
title: 归档维护记录
kind: flag
prompt: 提交从监控数据库遗留记录中取得的完整 Flag。
answer: "TTP{cctv_web_monitor_notes_8e4d6f2a}"
hint: |
  普通事件列表并不代表数据库中保存的全部记录。
match: trim
~~~
