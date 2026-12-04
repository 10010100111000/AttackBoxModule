---
summary: 从 CrushFTP 虚拟主机与认证绕过开始，完成 VFS 文件写入、PHP WebShell、凭据复用、SSH 立足点和 Erlang/OTP SSH CVE-2025-32433 Root。
level: medium
lab: soulmate
---

# Soulmate

## 场景

Soulmate 是一个 PHP 社区网站。主机还运行着 CrushFTP 文件传输服务、OpenSSH 和一个仅监听本机回环地址的 Erlang SSH daemon。

从外部 Web 服务开始，逐步调查虚拟主机、文件管理、应用目录、服务配置和本地 SSH 服务。所有阶段都发生在同一台 Linux 主机上。

## 任务

依次完成五个阶段：

1. 通过 CrushFTP 认证绕过取得管理访问，为当前账户建立指向 /opt/crushftp/flags 的只读 VFS 映射，下载 admin.txt 并提交 Admin Flag。
2. 再建立指向 PHP 文档根目录的 /webProd 可写 VFS 映射，上传 PHP WebShell，以 www-data 身份查询 SQLite 的 app_settings.web_flag 并提交 Web Flag。
3. 审计 Erlang SSH 启动脚本，从 TTP_CREDENTIAL_FLAG 配置标记提交 Credential Flag。
4. 使用发现的凭据通过 OpenSSH 登录 ben，提交 User Flag。
5. 从 ben 的 OpenSSH 会话转发 loopback TCP/2222，确认 Erlang/OTP SSH 5.2.9 版本，并利用 CVE-2025-32433 的预认证消息处理缺陷取得 root 执行能力，提交 Root Flag。已认证的 Erlang Shell 是另一条可验证的替代路径。

~~~quiz
title: CrushFTP Admin
kind: flag
prompt: |
  取得 CrushFTP 管理访问并提交 Admin Flag。
answer: "TTP{hxafczydee5rsvgd}"
match: trim
hint: 枚举 FTP 虚拟主机，检查认证状态和管理员用户管理功能。
~~~

~~~quiz
title: PHP WebShell
kind: flag
prompt: |
  通过 CrushFTP VFS 写入 Web 文档根目录并验证 PHP 执行，查询 SQLite 的 app_settings.web_flag 并提交 Web Flag。
answer: "TTP{yrx2zzy32um3ibat}"
match: trim
hint: 确认 VFS 虚拟目录实际映射到哪个本地路径。
~~~

~~~quiz
title: Erlang Credential
kind: flag
prompt: |
  检查 Erlang SSH 启动脚本中的 TTP_CREDENTIAL_FLAG 标记，提交 Credential Flag。
answer: "TTP{elxwzxrwwkvpafjq}"
match: trim
hint: 从 Web 服务账户可读取的服务启动文件入手。
~~~

~~~quiz
title: SSH User
kind: flag
prompt: |
  使用发现的凭据登录 OpenSSH 的 ben 账户，提交 User Flag。
answer: "TTP{bajia2thwfgp473x}"
match: trim
hint: 比较本机多个 SSH 服务的监听地址、端口和行为。
~~~

~~~quiz
title: Erlang Root
kind: flag
prompt: |
  转发 loopback Erlang SSH 服务并利用 CVE-2025-32433 取得 root 权限，提交 Root Flag。
answer: "TTP{5nvwfhwqc2yebnnu}"
match: trim
hint: 该服务使用 Erlang/OTP SSH 5.2.9；漏洞发生在认证前的 SSH 消息处理阶段。
~~~
