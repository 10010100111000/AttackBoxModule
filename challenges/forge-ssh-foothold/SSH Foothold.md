---
summary: Forge 的文件协作和主机账户需要保持适当隔离，请审查普通系统用户访问范围。
level: medium
lab: forge
---

# SSH Foothold

Forge 同时承担文件协作和主机运维任务。本练习要求从靶机初始状态开始，自行侦察公开业务与对外服务，沿着实际文件协作流程调查账户材料，最终取得普通系统用户访问权限。题面不预先提供域名、端口清单、SSH 服务信息或账户凭据。

~~~quiz
title: SSH Foothold
kind: flag
prompt: |
  提交 Forge 主机普通系统用户持有的完整 Flag。
answer: "TTP{cccccccccccccccc}"
match: trim
hint: 留意业务资料与账户访问之间是否存在关联。
~~~
