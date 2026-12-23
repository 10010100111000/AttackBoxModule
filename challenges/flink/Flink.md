---
category: Linux Privilege Escalation
level: medium
lab: flink
summary: 一套实时数据处理平台的管理界面被直接暴露在网络中，主机上的运行权限也留下了不合理的例外。请调查服务与系统之间的信任边界。
tags:
  - Sudo
---

# Flink

一套实时数据处理平台正在对外提供作业管理服务。运维人员为了方便提交任务，开放了集群的管理入口；主机上的权限配置似乎也没有经过同样仔细的检查。

从目标主机的公开服务开始，调查应用的任务执行方式与本机权限边界，最终取得系统最高权限。

~~~quiz
title: 识别 Dashboard 的 Flink 版本
kind: question
prompt: |
  Dashboard 当前运行的 Apache Flink 版本是多少？
answer: "2.0.0"
hint: |
  在 Overview 页面查看集群的版本信息。
match: trim
~~~

~~~quiz
title: 识别空作业提交的响应
kind: question
prompt: |
  提交未生成 Flink 数据流的 JAR 后，服务端返回的错误核心信息是什么？
answer: "No jobs included in application."
hint: |
  查看 JAR 运行请求的 HTTP 响应体，区分主类执行与 Flink 作业是否成功提交。
match: trim
~~~

~~~quiz
title: 取得服务账户的 Flag
kind: flag
prompt: |
  找到由平台服务身份读取的完整 User Flag 并提交。
answer: "TTP{m2k7p4x6n3q5vzab}"
hint: |
  观察管理界面如何接收并执行作业文件，再确认作业实际运行时使用的主机身份。
match: trim
~~~

~~~quiz
title: 取得 root 的 Flag
kind: flag
prompt: |
  完成本机权限提升，提交 root 权限下读取到的完整 Flag。
answer: "TTP{r7c2m5q9v4x6n3p7}"
hint: |
  检查当前账户可以免密运行的程序，并了解该程序如何处理用户提供的作业。
match: trim
~~~
