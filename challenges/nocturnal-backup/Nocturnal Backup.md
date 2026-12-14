---
summary: "管理员需要定期备份团队文档，请检查备份业务与应用运行权限的边界。"
level: medium
lab: nocturnal
---

# Nocturnal Backup

Nocturnal 为团队提供文档上传、查阅和管理功能。请从靶机初始状态开始，自行侦察公开服务并通过正常业务流程了解文档访问与管理功能。进一步检查备份操作如何处理输入，以及相关任务实际使用的应用服务身份。题面不预先提供域名、端口清单、管理入口或已有会话。

完成应用服务执行阶段的验证，提交对应的 Flag。

~~~quiz
title: 获取应用服务执行阶段的 Flag
kind: flag
prompt: |
  提交应用服务执行阶段对应的完整 Flag。
answer: "TTP{n52sjboqoin3oc4k}"
match: trim
hint: 观察正常备份操作的输入、处理结果和运行权限。
~~~
