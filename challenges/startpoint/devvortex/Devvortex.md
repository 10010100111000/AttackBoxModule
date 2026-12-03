---
summary: 某科技公司正在开发新的技术门户。检查公开站点及其内容管理系统，了解应用暴露的信息，并取得 Web 服务的初始访问权限。
level: intermediate
lab: devvortex
---

# 场景

某科技公司正在开发新的技术门户。公开站点与内容管理系统由不同的虚拟主机提供服务，管理员使用 CMS 管理网站内容。

请从公开页面开始，检查目标的 HTTP 服务、站点结构和应用行为，逐步找出能够进入管理界面的线索。

## 目标准备

将目标 IP 映射到本机 hosts 文件中的 `devvortex.trytopwn.test`，例如：

```text
<TARGET_IP> devvortex.trytopwn.test
```

不要预先添加其他子域名；开发站点的虚拟主机需要通过 HTTP Host 枚举发现。

# 任务

评估目标 Web 应用的安全性，并取得 Web 服务账户权限范围内的 Flag。

```quiz
title: 获取 Web Flag
kind: flag
prompt: |
  从公开技术门户开始进行枚举，利用应用中真实存在的安全缺陷获得 Web 服务执行上下文，并读取目标账户目录中的 Flag。
answer: "TTP{ijxgfqrlht3dvvgu}"
match: trim
```
