---
category: Web Security
tags:
  - Command Injection
summary: Chemistry 提供 CIF 晶体结构上传与分析服务，请检查文件处理链路的安全性。
level: easy
lab: chemistry
---

Chemistry CIF Analyzer 用于上传、保存并分析 Crystallographic Information File（CIF）。用户可以创建账户、管理自己的结构文件，并查看晶体组成、晶格参数和空间群信息。

请从公开 Web 应用开始，检查 CIF 文件从上传到解析的完整处理流程，取得应用主机上的用户访问权限，并提交对应 Flag。

**访问入口：** http://<靶机IP>:5000/

~~~quiz
title: 确认 CIF 解析触发操作
kind: question
prompt: |
  上传 CIF 文件后，哪个操作会触发服务端解析并显示晶体结构信息？
answer: "View"
match: ignore-case
hint: |
  区分文件上传保存与结构解析两个请求。上传成功后，从 Your Structures 列表打开对应结构，观察详情页的化学式和晶格信息。
~~~

~~~quiz
title: CIF Analyzer Web Foothold
kind: flag
prompt: |
  完成 CIF Analyzer 的安全评估，取得应用主机上的用户阶段 Flag。
answer: "TTP{zjwn4c7n6jic7uk2}"
match: trim
~~~
