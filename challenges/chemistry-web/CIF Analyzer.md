---
category: Web Security
tags:
  - Eval Injection
summary: 晶体结构分析平台允许用户上传 CIF 文件并查看解析结果，请评估文件处理功能的安全边界。
level: easy
lab: chemistry
---

Chemistry 的 CIF 分析服务用于上传、保存并解析 Crystallographic Information File（CIF）。用户可以创建账户、管理结构文件，并查看晶体组成、晶格参数和空间群信息。

请从公开 Web 应用开始，检查 CIF 文件从上传到解析的处理流程，并评估解析结果对应用运行环境的影响。最终取得应用服务账户的执行能力，并提交该阶段的 Flag。

**访问入口：** `http://<靶机IP>:5000/`

~~~quiz
title: CIF 文件解析服务的初始访问
kind: flag
prompt: |
  请提交通过 CIF 文件处理流程取得的应用服务账户可访问的完整 Flag。
answer: "TTP{q7m2x5k4n6p3rjta}"
hint: |
  关注应用如何解析上传的结构文件，以及解析结果对应用运行环境的影响。
match: trim
~~~
