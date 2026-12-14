---
summary: 调查 TCP 诊断功能中的参数处理问题，取得 Web 服务账户执行权限。
level: medium
lab: down
---

**访问入口：** http://<靶机IP>:80/。

# TCP Diagnostics

网络监控平台提供 URL 检查和 TCP 连通性诊断功能。请从靶机初始状态开始，自行侦察并识别公开应用，先熟悉正常的 URL 检查流程，再调查 TCP 诊断功能的输入验证与底层工具执行之间是否存在差异。题面不预先提供域名、端口清单或已有 Web 执行权限。

~~~quiz
title: Web Execution Flag
kind: flag
prompt: |
  利用 TCP 诊断工具的参数处理问题，取得应用服务账户执行阶段 Flag。
answer: "TTP{fcrpzxqpqgvqpu33}"
match: trim
hint: 留意输入值验证前后是否保持相同的形式。
~~~
