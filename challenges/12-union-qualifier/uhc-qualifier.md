---
category: Web Security
tags:
  - SQL Injection
  - MariaDB
summary: 资格赛正在核对选手资料，请确认报名业务的访问范围。
level: medium
lab: union
---

# 场景

UHC November Qualifiers 正在接受选手资格检查。网站会根据提交的选手名称返回不同结果，只有已经登记的选手会被识别为重复报名。

**访问入口：** `http://<靶机 IP>:80/`。

请从公开页面和正常查询开始，分析资格检查服务如何获取选手记录。

# 任务

调查资格检查功能，找到数据库中用于完成资格验证的 UHC Token，并提交 Flag。

~~~quiz
title: UHC Qualifier
kind: flag
prompt: |
  从公开的选手资格查询开始调查，取得数据库中的 UHC Token 并提交。
answer: "UHC{a22c70eda421a5a85a717e713de61e91}"
match: trim
hint: 先比较已登记选手与不存在选手的正常查询响应，再观察输入内容是否直接参与数据库查询。尝试确认原始查询返回的列数，并思考如何让查询结果包含另一张表中的字段。
~~~
