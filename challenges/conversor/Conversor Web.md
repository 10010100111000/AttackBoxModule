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

请熟悉报告转换的正常流程，审查用户提交的资料是否会影响应用服务的权限。提交应用服务阶段的 Flag。

**访问入口：** `http://<靶机IP>:80/`。

```quiz
title: 获取应用服务阶段的 Flag
kind: flag
prompt: |
  提交应用服务阶段对应的完整 Flag。
answer: "TTP{8ed9639b8ffe90ce}"
match: trim
hint: 结合站点公开的项目资料，观察输入文件与生成报告之间的关系。
```
