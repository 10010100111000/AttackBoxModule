---
summary: 从靶机初始状态开始检查文件转换业务、账户凭据与本地维护权限之间的边界。
level: easy
lab: conversor
---

# Conversor Root

Conversor 提供文件转换服务，主机还配置了受限的系统维护程序。请从分配的靶机初始状态开始，自行侦察对外服务与 Web 业务入口，通过真实文件处理路径取得普通 Linux 用户访问权限，再检查该账户被授予的系统维护程序。

检查实际安装的程序版本、sudo 授权范围，以及它在检查运行中解释器进程时所信任的环境。题面不预先提供域名、端口清单、SSH 服务信息或已有用户立足点。

利用真实的本地权限边界问题取得 root 权限，并提交 Root Flag。

~~~quiz
title: Root Flag
kind: flag
prompt: |
  取得 Conversor 主机的 root 权限，读取并提交 Root Flag。
answer: "TTP{46896c3fa0e8f3bb}"
match: trim
hint: 查看系统维护功能使用了哪些权限，以及它处理的数据来自哪里。
~~~
