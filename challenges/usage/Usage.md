---
category: Linux Privilege Escalation
tags:
  - SQLi
  - File Upload
  - Sudo
summary: 一家日常博客平台开放文章与账户服务，站点还提供受限的管理功能。请评估公开业务与主机维护流程之间的安全边界。
level: hard
lab: usage
---

Daily Blogs 是一个提供公开文章与用户账户服务的网站。访客可以浏览文章、注册账户并使用账户恢复功能。站点还提供管理功能，但公开导航不会列出所有可访问入口。

请从公开业务开始，了解账户功能与主机日常维护之间的关系。

**访问入口：** `http://<TARGET_IP>:80/`。公开 Web 服务开放在 TCP 80；后续主机访问使用 TCP 22。将目标 IP 添加到本机 hosts 文件：

```text
<TARGET_IP> usage.trytopwn.test
```

不要预先添加未发现的子域名；管理入口应通过正常的 HTTP 资产枚举发现。

**任务**

完成对目标的安全评估，先取得 Web 应用运行环境中的普通账户访问，再继续调查主机维护与权限边界，最终取得系统最高权限。

```quiz
title: Web foothold (User Flag)
kind: flag
prompt: |
  从 Daily Blogs 的公开业务开始调查，取得 Web 应用运行账户的权限，并提交该账户持有的完整 Flag。
hint: |
  账户恢复接口的响应可能泄露数据库查询结果。检查管理后台的账户认证和头像上传功能，确认上传内容最终由哪个服务账户执行。
answer: "TTP{ylvdllgpxmtr72a5}"
match: trim
```

```quiz
title: System privilege (Root Flag)
kind: flag
prompt: |
  从公开入口独立开始，完成应用 foothold、主机账户访问和维护权限审查，取得系统最高权限并提交对应的完整 Flag。
hint: |
  取得 Web 运行账户后，检查 SSH 访问、Monit 配置与账户凭据复用。进入维护账户后，重点审查 sudo 对归档工具的授权及其参数解析行为。
answer: "TTP{xwzjtwluo47hecaf}"
match: trim
```
