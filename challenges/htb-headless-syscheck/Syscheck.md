---
summary: "系统维护工具为普通用户提供便利，其执行权限是否符合运维职责？"
level: medium
lab: htb-headless
---

从分配的靶机初始状态开始，自行侦察对外服务并识别 Headless 的公开支持入口。通过真实的支持请求处理流程取得普通 Linux 用户访问权限，再检查该账户承担的系统维护职责，核对相关程序和资料的权限，完成系统管理员阶段的验证。题面不预先提供域名、端口清单、SSH 服务信息或已有 Shell，也不要求先完成其他 Challenge。

~~~quiz
title: 获取系统管理员的 Flag
kind: flag
prompt: |
  提交系统最高权限阶段对应的完整 Flag。
answer: "TTP{bbbbbbbbbbbbbbbb}"
match: trim
hint: 比较维护程序的运行身份与它所使用资料的管理权限。
~~~
