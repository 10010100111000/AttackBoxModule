---
category: Web Security
tags:
  - File Upload
  - File Write
summary: "扫描结果转换服务接收用户文件，请核对转换业务与应用服务身份之间的边界。"
level: medium
lab: conversor
---

Conversor 将 Nmap XML 扫描结果转换为 HTML 报告。注册登录后，用户可以上传扫描文件和样式表，生成可浏览的报告。

请从公开网站开始，熟悉报告转换的正常流程，审查用户提交的文件及样式表如何影响应用服务的文件处理边界，并提交应用服务阶段的 Flag。

**访问入口：** 目标使用 `conversor.htb` 虚拟主机。将目标 IP 映射到该域名后访问 `http://conversor.htb/`。

```quiz
title: 获取应用服务阶段的 Flag
kind: flag
prompt: |
  提交应用服务阶段对应的完整 Flag。
answer: "TTP{8ed9639b8ffe90ce}"
match: trim
hint: 检查 XML 与 XSLT 的处理流程，留意上传文件名如何决定保存位置，以及样式表是否能产生额外文件输出。
```
