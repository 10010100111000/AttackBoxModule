---
category: Linux Privilege Escalation
tags:
  - SSH
  - Sudo
summary: 系统监控工具在创建日志时使用了不安全的权限设置。检查低权限用户能否影响高权限日志文件。
level: easy
lab: outbound
---

# Outbound Root

Outbound 主机运行着邮件服务和系统监控工具。调查员工邮件中保存的主机访问凭据，以及维护工具创建日志时的文件权限边界，最终取得目标系统的 root 权限。

**初始 Webmail 凭据：** `tyler` / `LhKL1o9Nm3X2`。

~~~quiz
title: 获取邮件服务的内部审计 Flag
kind: flag
prompt: |
  完成 Webmail 执行阶段，提交邮件服务对应的完整 Flag。
answer: "TTP{4uckdd2bwoek2h67}"
match: trim
hint: |
  从公开 Webmail 入口开始，检查 Roundcube 版本与设置图片上传流程中的参数处理。
~~~

~~~quiz
title: 获取 Jacob 邮箱迁移记录中的 Flag
kind: flag
prompt: |
  恢复 Jacob 的邮箱访问能力，提交迁移审计邮件正文中的完整 Flag。
answer: "TTP{ukazt5koihnwrw3v}"
match: trim
hint: |
  利用 Web 执行能力检查 Roundcube Session 数据，结合应用配置中的密钥和解密工具恢复 Jacob 的邮箱密码。
~~~

~~~quiz
title: 获取 Jacob Linux 用户的 Flag
kind: flag
prompt: |
  从 Jacob 的邮箱中恢复独立 SSH 凭据，通过 SSH 登录并提交 User Flag。
answer: "TTP{ie36nxbueaxhz7he}"
match: trim
hint: |
  邮箱中提供的主机凭据与 Webmail 密码不同。检查账户凭据轮换邮件，再通过 SSH 验证 Jacob 的系统身份。
~~~

~~~quiz
title: 获取系统 Root Flag
kind: flag
prompt: |
  完成系统监控工具的权限边界利用，提交 Root Flag。
answer: "TTP{r6336uwggg6ciwgr}"
match: trim
hint: |
  以普通系统用户身份检查获准执行的系统监控工具如何初始化日志，以及日志目录和文件的权限是否允许低权限用户影响高权限进程写入的目标。
~~~
