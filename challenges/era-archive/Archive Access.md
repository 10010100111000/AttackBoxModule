---
category: Web Security
tags:
  - IDOR
summary: 文件平台允许成员管理和下载自己的资料。请确认历史归档是否始终受到账户权限约束。
level: easy
lab: era
---

Era Storage 为成员提供文件上传、管理与下载功能。请从公开网站进入文件平台，检查文件访问权限是否始终与当前账户一致，并取得归档材料中的标记。

**访问入口：** `http://<靶机IP>:80/`。从首页提供的链接进入文件平台。

~~~quiz
title: 归档资料访问标记
kind: flag
prompt: |
  提交文件平台归档材料中取得的完整 Flag。
answer: "TTP{4rht22etlbor44mu}"
match: trim
hint: |
  比较文件列表中可见的记录与下载接口返回的文件，留意请求中的对象编号是否受到当前账户范围限制。
~~~
