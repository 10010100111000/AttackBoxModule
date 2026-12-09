---
summary: 竞拍平台正在开放库存浏览和在线出价，请审查业务操作与账户权限之间的边界。
level: hard
lab: gavel
---

# Gavel — Complete

Gavel 的访客可以注册账户、浏览库存并参与竞拍。运营团队希望了解，普通业务操作能够接触到哪些记录和权限。

从公开站点开始调查。完成库存、网站运行身份、普通系统用户和系统管理员四个目标。各提交框对应不同业务区域或账户身份，请按其要求提交。

```quiz
title: Inventory SQL Injection (Flag 01)
kind: flag
prompt: |
  提交竞拍库存审计记录中的完整 Flag。
answer: "TTP{gavelasqli2m4p7x}"
match: trim
hint: 比较正常库存浏览时各项功能的业务表现。
```


```quiz
title: Runkit PHP Execution (Flag 02)
kind: flag
prompt: |
  提交竞拍网站运行账户持有的完整 Flag。
answer: "TTP{gavelbweb2m4p7xy}"
match: trim
hint: 留意竞拍管理操作何时影响实际业务结果。
```


```quiz
title: Local User Access (Flag 03)
kind: flag
prompt: |
  提交竞拍系统普通用户账户持有的完整 Flag。
answer: "TTP{gavelcusr2m4p7xy}"
match: trim
hint: 区分应用中的身份和主机上的身份。
```


```quiz
title: Root Privilege Escalation (Flag 04)
kind: flag
prompt: |
  提交竞拍主机系统管理员持有的完整 Flag。
answer: "TTP{gaveldroot2m4p7x}"
match: trim
hint: 检查日常维护功能的授权范围与处理结果。
```
