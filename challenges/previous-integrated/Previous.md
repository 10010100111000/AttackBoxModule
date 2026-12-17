---
category: Linux Privilege Escalation
tags:
  - Authentication Bypass
  - Path Traversal
  - SSH
  - Terraform
  - Sudo
summary: PreviousJS 的文档门户与下载服务存在访问边界问题。请从公开站点开始，逐步验证应用、账户与系统管理权限。
level: medium
lab: previous
---

# Previous

PreviousJS 提供产品主页、开发者文档和示例下载。主机由开发者账户维护，基础设施任务则通过受限的管理流程执行。请从公开站点开始，检查应用访问控制、文件处理和主机权限之间的信任边界。

~~~quiz
title: 获取文档门户的 Flag
kind: flag
prompt: |
  绕过文档门户的访问限制，提交页面展示的完整 Web Flag。
answer: "TTP{gm2sdquxjthdr77i}"
match: trim
hint: |
  先检查公开站点和受保护的 Docs 页面。关注 Next.js Middleware 如何判断子请求，以及应用使用的 Next.js 版本。正常登录流程与 Middleware 本身的授权边界是两个不同问题。
~~~

~~~quiz
title: 获取下载服务的 Flag
kind: flag
prompt: |
  检查示例下载接口的文件路径处理，读取并提交完整 File Flag。
answer: "TTP{6vmfoel4dhdxijrn}"
match: trim
hint: |
  先查看正常下载的示例文件，再检查下载接口如何把 example 参数转换为本地文件路径。注意路径拼接和路径规范化是否真正限制在示例目录内。
~~~

~~~quiz
title: 获取 Linux 普通用户的 Flag
kind: flag
prompt: |
  恢复有效主机凭据，通过 SSH 登录开发者账户并提交 User Flag。
answer: "TTP{ybwoppvfwgcv5ey3}"
match: trim
hint: |
  下载接口不仅能读取独立 Flag 文件，也能读取编译后的 NextAuth 处理程序。检查其中的凭据配置，再确认该凭据是否同时用于 Linux SSH 账户。
~~~

~~~quiz
title: 获取 root 用户的 Flag
kind: flag
prompt: |
  检查 Terraform 的 sudo 授权和 Provider 文件处理行为，取得 root 权限并提交 Root Flag。
answer: "TTP{rqrnzllygn5hbnzn}"
match: trim
hint: |
  登录开发者账户后检查 sudo 授权及环境变量保留规则。关注 Terraform 的 TF_VAR_ 变量、source_path 校验和符号链接最终指向的位置。
~~~
