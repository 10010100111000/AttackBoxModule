---
summary: Forge 的文件协作和主机账户需要保持适当隔离，请审查普通系统用户访问范围。
level: medium
lab: forge
---

# SSH Foothold

Forge 同时承担文件协作和主机运维任务。本练习的目标是取得普通系统用户访问权限，并提交该身份持有的 Flag。

可以接续同一 Lab 的其他练习；探索过程中取得的材料是否能用于主机访问，需要自行确认。

~~~quiz
title: SSH Foothold
kind: flag
prompt: |
  提交 Forge 主机普通系统用户持有的完整 Flag。
answer: "TTP{cccccccccccccccc}"
match: trim
hint: 留意业务资料与账户访问之间是否存在关联。
~~~
