---
category: Web Security
tags:
  - Command Injection
summary: Chemistry 提供 CIF 晶体结构上传与分析服务，请检查文件处理链路的安全性。
level: easy
lab: chemistry
---

Chemistry CIF Analyzer 用于上传、保存并分析 Crystallographic Information File（CIF）。用户可以创建账户、管理自己的结构文件，并查看晶体组成、晶格参数和空间群信息。

请从公开 Web 应用开始，检查 CIF 文件从上传到解析的完整处理流程。利用解析过程中的安全问题取得应用服务账户 `app` 的命令执行能力，并读取该账户可访问的 Web 阶段 Flag。此题不要求恢复 SSH 凭据或登录其他系统账户。

**访问入口：** http://靶机IP:5000/

~~~quiz
title: CIF Analyzer Web Foothold
kind: flag
prompt: |
  通过 CIF 文件解析流程取得 `app` 服务账户执行能力，并提交 `/home/app/web.txt` 中的完整 Web Flag。
answer: "TTP{q7m2x5k4n6p3rjta}"
match: trim
~~~
