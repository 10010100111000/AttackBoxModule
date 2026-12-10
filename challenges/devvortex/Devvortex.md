---
summary: Devvortex 是一家数字服务公司。检查其公开网站与内容管理站点，寻找应用暴露的信息，并取得 Web 服务账户的初始访问权限。
level: medium
lab: devvortex
---

# 场景

Devvortex 是一家数字服务公司。公开网站展示其业务、项目与联系方式；网站内容由独立的内容管理站点维护。

请从公开网站开始，检查 HTTP 服务、站点结构和应用行为，逐步找出内容管理系统的入口及其安全问题。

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
