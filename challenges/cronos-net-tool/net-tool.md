---
summary: "运维人员使用网络诊断功能检查连通性，请核对该业务的实际运行权限。"
level: medium
lab: cronos
---

Cronos 的运维页面提供网络连通性诊断。请从靶机初始状态开始，自行侦察公开服务，识别目标的 DNS 区域和公开 Web 站点，再通过实际发现的管理站点认证流程进入运维页面。熟悉正常网络诊断操作后，审查该功能是否超出了业务所需的权限范围。题面不预先提供域名、管理站点地址、端口清单或已有会话。

~~~quiz
title: 获取服务执行阶段的 User Flag
kind: flag
prompt: |
  提交服务执行阶段对应的完整 User Flag。
answer: "TTP{qadsvj5r3akpj4yq}"
match: trim
hint: 比较正常诊断操作与实际处理结果。
~~~
