---
summary: Forge 的文件协作和主机账户需要保持适当隔离，请审查普通系统用户访问范围。
level: medium
lab: forge
---

# SSH Foothold

Forge 同时承担文件协作和主机运维任务。本练习要求从全新靶机实例开始，独立完成公开画廊、内部管理门户和 FTP 文件资料的调查，再验证取得的材料是否能够用于 SSH 主机访问。不得依赖其他 Challenge 的会话、Flag 或已取得的主机权限。

**访问入口：** `http://<靶机IP>:80/`。直接访问公开画廊，无需 hosts 映射。

~~~quiz
title: SSH Foothold
kind: flag
prompt: |
  提交 Forge 主机普通系统用户持有的完整 Flag。
answer: "TTP{cccccccccccccccc}"
match: trim
hint: 留意业务资料与账户访问之间是否存在关联。
~~~
