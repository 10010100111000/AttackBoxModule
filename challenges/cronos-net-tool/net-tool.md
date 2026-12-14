---
summary: "运维人员使用网络诊断功能检查连通性，请核对该业务的实际运行权限。"
level: medium
lab: cronos
---

请从全新靶机实例开始，不依赖其他 Challenge 的会话、Flag 或已取得的服务账户权限。先从目标 IP 的 DNS 与 HTTP 服务发现运维页面，再通过正常操作了解网络连通性诊断的输入与结果，审查该功能是否超出了业务所需的权限范围。

**初始入口：** 目标 IP 的 TCP/UDP 53（DNS）和 TCP/80（HTTP）。\n\n提交服务执行阶段对应的 User Flag。

~~~quiz
title: 获取服务执行阶段的 User Flag
kind: flag
prompt: |
  提交服务执行阶段对应的完整 User Flag。
answer: "TTP{qadsvj5r3akpj4yq}"
match: trim
hint: 比较正常诊断操作与实际处理结果。
~~~
