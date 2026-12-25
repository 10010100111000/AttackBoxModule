---
category: Web Security
tags:
  - SQL Injection
summary: MonitorsThree 的客户门户提供了账户恢复功能，但内部记录与网站展示的信息未必一致。
level: medium
lab: monitorsthree
---

MonitorsThree 正准备对外提供一份平台安全评估报告。在评估开始前，客户希望你先核实网站上的账户恢复流程，以及业务数据是否存在非预期的读取途径。

**访问入口：** `http://<靶机IP>:80/`。如需访问站点域名，请将 `monitorsthree.ttp` 指向靶机 IP。

~~~quiz
title: Web Flag
kind: flag
prompt: |
  取得业务门户数据库中保存的完整 Web Flag。
answer: "TTP{monitorsweb4h2qx}"
match: trim
hint: |
  观察账户恢复页面对于不同账户输入的反馈，并检查业务数据的字段。
~~~
