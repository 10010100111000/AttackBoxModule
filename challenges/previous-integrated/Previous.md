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

PreviousJS 提供产品主页、开发者文档和示例下载。主机由开发者账户维护，基础设施任务则通过受限的管理流程执行。请从公开站点开始，检查文档访问、文件下载、主机账户和 Terraform 管理权限之间的信任边界。

本题包含四个阶段，分别提交 Web、File、User 和 Root Flag。

**访问入口：** http://previous.test/

将 `previous.test` 解析到靶机 IP。目标通过 HTTP/80 和 SSH/22 提供服务。本题从全新靶机开始，不依赖其他 Challenge 的完成记录或已有会话。

~~~quiz
title: 获取文档门户的 Flag
kind: flag
prompt: |
  绕过文档门户的访问限制，提交页面显示的完整 Web Flag。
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
  从公开入口重新完成必要的 Web 调查，恢复有效主机凭据并通过 SSH 登录，提交 User Flag。
answer: "TTP{ybwoppvfwgcv5ey3}"
match: trim
hint: |
  下载接口不仅能读取独立 Flag 文件，也能读取编译后的 NextAuth 处理程序。检查其中的凭据配置，再确认该凭据是否同时用于 Linux SSH 账户。
~~~

~~~quiz
title: 获取系统管理员的 Flag
kind: flag
prompt: |
  从公开入口重新完成 Web、文件读取和 SSH 前置流程，审查 Terraform 的 sudo 权限并提交 Root Flag。
answer: "TTP{rqrnzllygn5hbnzn}"
match: trim
hint: |
  登录 Jeremy 后先检查 sudo -l 和 Terraform CLI 配置。关注 sudo 是否保留 HOME、用户配置中的 provider dev_overrides，以及 Terraform Provider 对 source_path 的校验是否能识别符号链接最终指向的位置。
~~~
