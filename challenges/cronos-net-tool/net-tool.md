---
category: Web Security
tags:
  - Command Injection
summary: 运维人员使用网络诊断功能检查连通性，请核对该业务的实际运行权限。
level: medium
lab: cronos
---

Cronos 的运维页面提供网络连通性诊断。请通过正常操作了解其输入与结果，审查该功能是否超出了业务所需的权限范围。

提交服务执行阶段对应的 User Flag。

~~~quiz
title: 网络诊断服务的运行账户
kind: flag
prompt: |
  请提交运行 Cronos 网络诊断功能的服务账户持有的完整 User Flag。
answer: "TTP{qadsvj5r3akpj4yq}"
match: trim
hint: 比较正常诊断操作与实际处理结果。
~~~
