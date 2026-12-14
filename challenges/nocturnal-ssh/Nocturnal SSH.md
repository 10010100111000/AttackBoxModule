---
summary: "应用服务和系统账户分属不同身份，站点侧访问是否会影响普通用户的账户安全？"
level: easy
lab: nocturnal
---

# Nocturnal SSH

Nocturnal 的文档服务和 Linux 主机账户使用不同的身份边界。请从靶机初始状态开始，自行侦察对外服务并完成必要的文档访问与管理流程，再调查应用配置和主机账户之间的关系，取得普通系统用户的访问权限。题面不预先提供域名、端口清单、SSH 服务信息或已有应用立足点。

提交主机普通用户阶段的 Flag。

~~~quiz
title: 获取主机普通用户的 Flag
kind: flag
prompt: |
  提交主机普通用户阶段对应的完整 Flag。
answer: "TTP{azxwrmwta65iiez3}"
match: trim
hint: 区分应用身份与系统身份，留意相关账户资料的保护方式。
~~~
