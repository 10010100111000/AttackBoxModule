---
category: Linux Privilege Escalation
tags:
  - Command Injection
summary: "日志处理服务会把记录转换为便于审计的文本。维护人员相信，结构化字段不会改变处理程序本身的行为。"
level: hard
lab: caption
---

# Log Processing Service

Caption Networks 的日志处理服务负责将网关记录转换为统一格式。该服务仅供本机运维程序调用，普通用户无法直接从网络访问它。

请从靶机初始状态开始，自行侦察对外服务与业务入口，沿着真实的 GitBucket、客户门户和内部文件服务流程取得普通 Linux 运维账户访问权限。随后检查本机日志处理服务的接口定义与实现，确认日志数据如何被处理，并取得系统管理员保管的最终证明。题面不预先提供域名、端口清单、SSH 服务信息或已有运维账户立足点。

~~~quiz
title: 获取系统管理员的 Flag
kind: flag
prompt: |
  提交 Caption Networks 系统管理员保管的完整 Flag。
answer: "TTP{q3v6b2m7r5x7c4nd}"
match: trim
~~~
