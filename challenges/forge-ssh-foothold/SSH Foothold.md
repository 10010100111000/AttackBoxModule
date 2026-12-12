---
category: Linux Fundamentals
tags:
  - SSH
summary: Forge 的文件协作和主机账户需要保持适当隔离，请审查普通系统用户访问范围。
level: medium
lab: forge
---

Forge 团队共用文件协作平台，只有部分成员负责维护主机。请核对主机用户的访问范围，提交普通系统用户的 Flag。

~~~quiz
title: SSH Foothold
kind: flag
prompt: |
  提交 Forge 主机普通系统用户持有的完整 Flag。
answer: "TTP{cccccccccccccccc}"
match: trim
hint: 留意业务资料与账户访问之间是否存在关联。
~~~
