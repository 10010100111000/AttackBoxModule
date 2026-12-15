---
category: Linux Privilege Escalation
tags:
  - SSH
  - Sudo
  - below
  - CVE-2025-27591
  - Symlink
summary: 系统监控工具在创建日志时使用了不安全的权限设置。检查低权限用户能否影响高权限日志文件。
level: easy
lab: outbound
---

# Outbound Root

Outbound 主机使用系统监控工具收集运行状态和日志。请从公开 Webmail 入口开始，独立完成必要的 Web 利用、邮箱凭据恢复和 SSH 登录，再调查 Jacob 获准执行的系统维护工具及其文件权限边界。

**Web 入口：** http://mail.outbound.test/

**SSH 服务：** `mail.outbound.test:22`

请将靶机 IP 映射到 `mail.outbound.test`。本题不依赖其他 Challenge 的完成记录或预先取得的 Jacob 会话。最终目标是取得靶机容器内 root 权限；不涉及宿主机提权。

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
  以 Jacob 身份检查 sudo 授权的 below 版本及其日志目录权限。重点观察 root 日志文件是否允许普通用户控制符号链接目标，以及程序启动时如何设置日志权限。
~~~
