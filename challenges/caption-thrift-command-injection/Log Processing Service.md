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

请从全新靶机实例开始，不依赖其他 Challenge 的会话、Flag 或已取得的主机权限。从公开 Caption 门户开始，独立完成 GitBucket 信息收集、共享缓存投毒、H2C 访问内部文件服务和 Margo SSH 凭据恢复，再审查本机 Thrift 服务的接口定义与实现，取得系统管理员保管的最终证明。

**初始访问入口：** `http://caption.ttp/`。将目标 IP 映射到 `caption.ttp` 后从公开门户开始；SSH TCP/22 只在恢复 Margo 凭据后使用。

~~~quiz
title: 获取系统管理员的 Flag
kind: flag
prompt: |
  提交 Caption Networks 系统管理员保管的完整 Flag。
answer: "TTP{q3v6b2m7r5x7c4nd}"
match: trim
~~~
