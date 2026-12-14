---
summary: "普通用户获准参与远程维护，其操作是否始终保持在授权范围内？"
level: medium
lab: forge
---

# Remote Manage

Forge 同时提供公开图片协作、内部文件资料和主机运维功能。请从靶机初始状态开始，自行侦察公开业务与对外服务，沿着真实应用和文件传输流程取得普通 Linux 用户访问权限，再审查系统维护功能及其实际运行权限，验证普通用户与系统管理员之间的边界。题面不预先提供域名、端口清单、SSH 服务信息或账户凭据，也不要求先完成其他 Challenge。

~~~quiz
title: 获取系统管理员的 Flag
kind: flag
prompt: |
  提交系统最高权限阶段对应的完整 Flag。
answer: "TTP{dddddddddddddddd}"
match: trim
hint: 比较维护功能在正常和异常情况下的处理行为。
~~~
