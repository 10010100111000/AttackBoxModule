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

请从分配的靶机初始状态开始，自行侦察对外服务与业务入口，调查账户功能、隐藏业务主机与主机日常维护之间的关系。题面不预先提供域名、端口清单、SSH 服务信息或内部业务入口。

**访问入口：** http://<靶机IP>:80/。如果访问时收到重定向，请检查 Location 响应头，根据实际返回的主机名配置本地解析。不要预先添加尚未发现的子域名；如果目标存在独立虚拟主机，应通过正常的 HTTP 资产枚举发现后再添加。

**任务**

完成对目标的安全评估，先取得 Web 应用运行环境中的普通账户访问，再继续调查主机维护与权限边界，最终取得系统最高权限。

~~~quiz
title: Web foothold (User Flag)
kind: flag
prompt: |
  从 Daily Blogs 的公开业务开始调查，取得 Web 应用运行账户的权限，并提交该账户持有的完整 Flag。
answer: "TTP{ylvdllgpxmtr72a5}"
match: trim
~~~

~~~quiz
title: System privilege (Root Flag)
kind: flag
prompt: |
  继续调查主机上的维护任务与权限配置，取得系统最高权限并提交对应的完整 Flag。
answer: "TTP{xwzjtwluo47hecaf}"
match: trim
~~~
