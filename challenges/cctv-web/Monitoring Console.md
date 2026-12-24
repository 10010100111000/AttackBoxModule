---
category: Web Security
level: easy
lab: cctv
summary: SecureVision 正在迁移旧版监控平台。检查仍在运行的监控系统，找回一条迁移过程中遗漏的历史数据。
tags:
  - SQLi
---

SecureVision 正在将摄像头监控业务迁移到新平台。迁移前，运营团队需要核对旧系统中遗留的数据。

请先将靶机 IP 映射到本机 hosts 文件中的 `cctv.ttp`，再访问 `http://cctv.ttp/`，从公开网站进入员工使用的监控平台并检查业务数据。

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
title: 迁移遗留监控数据
kind: flag
prompt: 提交从旧监控数据库中取得的完整 Flag。
answer: "TTP{cctv_web_monitor_notes_8e4d6f2a}"
hint: |
  普通事件列表并不代表数据库中保存的全部记录。
match: trim
~~~
