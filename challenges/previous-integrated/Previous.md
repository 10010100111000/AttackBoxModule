---
category: Linux Privilege Escalation
tags:
  - Next.js
  - Authentication Bypass
  - Path Traversal
  - File Read
  - Credential Recovery
  - SSH
  - Sudo
  - Terraform
  - Symlink
summary: PreviousJS 的文档门户与下载服务存在访问边界问题。请从公开站点开始，逐步验证应用、账户与系统管理权限。
level: medium
lab: previous
---

# Previous

PreviousJS 提供产品主页、开发者文档和示例下载。初始业务域名为 previous.test，请将其映射到靶机 IP。主机由开发者账户维护，基础设施任务则通过受限的管理流程执行。请从公开站点开始，检查应用访问控制、文件处理和主机权限之间的信任边界。

~~~quiz
title: 获取文档门户的 Flag
kind: flag
prompt: |
  绕过文档门户的访问限制，提交页面展示的完整 Web Flag。
answer: "TTP{gm2sdquxjthdr77i}"
match: trim
hint: |
  比较匿名访问与登录后访问 Docs 时的响应差异，检查请求经过中间件时，身份验证状态是如何被判定的。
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
  下载接口可以读取应用目录之外的文件。检查应用保存的认证配置与主机账户之间的关系，再确认恢复的信息能否用于 SSH 登录。
~~~

~~~quiz
title: 获取 root 用户的 Flag
kind: flag
prompt: |
  检查 Terraform 的 sudo 授权和 Provider 文件处理行为，取得 root 权限并提交 Root Flag。
answer: "TTP{rqrnzllygn5hbnzn}"
match: trim
hint: |
  检查 Terraform 管理任务的授权范围与配置加载方式。关注用户可控的配置值在被 Provider 使用时，是否仍然受到相同的路径约束。
~~~
