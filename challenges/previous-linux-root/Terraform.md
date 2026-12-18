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
summary: 主机允许开发者账户以管理员身份执行 Terraform。检查 CLI 配置、Provider 加载和文件路径校验之间的信任关系。
level: medium
lab: previous
---

# Terraform Administration

PreviousJS 主机将基础设施管理任务委托给 Terraform。初始业务域名为 previous.test，请将其映射到靶机 IP。请检查应用与主机之间的信任边界，确认开发者账户获得的管理授权是否真正限制了 Terraform 的文件访问能力。

~~~quiz
title: 获取文档门户的 Flag
kind: flag
prompt: |
  绕过文档门户的访问限制，提交页面展示的完整 Web Flag。
answer: "TTP{gm2sdquxjthdr77i}"
match: trim
hint: |
  对比匿名访问和正常登录后的 Docs 响应。检查 Next.js Middleware 使用的子请求标识，以及当前 Next.js 版本是否存在相关的授权绕过问题。
~~~

~~~quiz
title: 获取下载服务的 Flag
kind: flag
prompt: |
  检查示例下载接口的文件路径处理，读取并提交完整 File Flag。
answer: "TTP{6vmfoel4dhdxijrn}"
match: trim
hint: |
  检查下载接口如何把 example 参数转换为本地文件路径。比较路径规范化前后的访问范围。
~~~

~~~quiz
title: 获取 Linux 普通用户的 Flag
kind: flag
prompt: |
  恢复有效主机凭据，通过 SSH 登录 Jeremy 并提交 User Flag。
answer: "TTP{ybwoppvfwgcv5ey3}"
match: trim
hint: |
  下载接口可能读取编译后的 NextAuth handler。检查其中的 Credentials provider 配置，并确认恢复的凭据是否能够用于主机登录。
~~~

~~~quiz
title: 获取 root 用户的 Flag
kind: flag
prompt: |
  检查 Terraform 管理流程中的权限边界，取得 root 权限并提交 Root Flag。
answer: "TTP{rqrnzllygn5hbnzn}"
match: trim
hint: |
  检查 Terraform 管理任务的授权范围与配置加载方式。关注用户可控的配置值在被 Provider 使用时，是否仍然受到相同的路径约束。
~~~
