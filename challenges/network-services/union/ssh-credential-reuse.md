---
summary: 资格验证服务与远程管理服务运行在同一主机上。调查应用配置与系统账户之间是否存在不应共享的信任关系。
level: medium
lab: union
---

# 场景

你已经取得 UHC 资格 Token，并通过正常资格验证流程获得了后续访问权限。主机还运行着一个远程管理服务。

请继续调查网站使用的数据库账户、应用配置与远程登录之间的关系。

# 任务

利用应用与数据库之间的配置边界问题，恢复远程账户的有效凭据，通过 SSH 登录系统并提交 User Flag。

~~~quiz
title: Hidden Credentials
kind: flag
prompt: |
  从应用的数据库交互和文件访问能力入手，取得 uhc 系统账户的 SSH 访问权限，并读取 /home/uhc/user.txt。
answer: "TTP{replace-during-ci-release}"
match: trim
hint: 关注数据库账户除常规查询之外还拥有的文件访问能力，并比较应用凭据与系统账户的认证信息。
~~~
