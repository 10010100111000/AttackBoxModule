---
category: Linux Privilege Escalation
tags:
  - Sudo
  - Terraform
  - Symlink
summary: 主机允许开发者账户以管理员身份执行 Terraform。检查 CLI 配置、Provider 加载和文件路径校验之间的信任关系。
level: medium
lab: previous
---

# Terraform Administration

PreviousJS 主机将基础设施管理任务委托给 Terraform。请从公开站点开始，独立完成文档访问、文件读取和主机凭据调查，再通过 SSH 登录 Jeremy，检查这项管理授权是否真正限制了 Provider 的执行权限。

**访问入口：** http://previous.test/

将 `previous.test` 解析到靶机 IP。目标提供 HTTP/80 和 SSH/22。本题不依赖其他 Challenge 的完成记录或预先取得的 Jeremy 会话；从公开入口重新完成前置流程，最终只提交 Root Flag。

~~~quiz
title: 获取系统管理员的 Flag
kind: flag
prompt: |
  利用 Terraform 管理流程中的权限边界问题取得 root 权限，并提交完整 Root Flag。
answer: "TTP{rqrnzllygn5hbnzn}"
match: trim
hint: |
  登录 Jeremy 后检查 sudo -l，确认获准执行的 Terraform 命令及环境变量保留规则。再阅读 ~/.terraformrc 的 dev_overrides 配置和实际 Provider 源码，关注 source_path 的路径校验是否会跟随符号链接解析最终目标。
~~~
