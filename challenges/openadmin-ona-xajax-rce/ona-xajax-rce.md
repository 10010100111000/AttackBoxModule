---
summary: "网络资产平台帮助运维人员检查设备状态，请核对它与主机账户之间的访问边界。"
level: medium
lab: openadmin
---

OpenNetAdmin 提供网络资产管理与设备诊断功能。请从靶机初始状态开始，自行侦察公开服务并识别网络资产管理应用，熟悉平台的正常操作，再审查业务功能是否会影响主机账户的安全。沿着实际应用执行路径取得普通 Linux 用户访问权限。题面不预先提供域名、端口清单、SSH 服务信息或已有应用执行权限。

**访问入口：** `http://<靶机IP>:80/ona/`。这是 OpenNetAdmin 的直接 Web 入口，无需先进行端口扫描。



~~~quiz
title: 获取主机普通用户的 Flag
kind: flag
prompt: |
  提交主机普通用户阶段对应的完整 Flag。
answer: "TTP{m4wmvwiyzucaj6ip}"
match: trim
hint: 先识别实际组件，再观察日常诊断功能的处理方式。
~~~
