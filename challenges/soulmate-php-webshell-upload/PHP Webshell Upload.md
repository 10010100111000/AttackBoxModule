---
category: Web Security
tags:
  - File Upload
summary: "文件服务与社区应用部署在同一主机，文件管理权限能否影响社区业务？"
level: medium
lab: soulmate
---
Soulmate 的文件协作门户与社区应用运行在同一台主机上，但由不同服务身份处理。请从公开文件门户开始，检查文件管理功能与社区 Web 目录之间的权限边界，验证文件写入是否能够影响社区应用的执行环境。

本题只提交社区应用服务的 Flag。无需先完成 CrushFTP Admin Access 或其他 Soulmate Challenge。

**访问入口：**
- 社区主站：`http://soulmate.trytopwn.test/`
- 文件门户：`http://ftp.soulmate.trytopwn.test/`

请将以上两个主机名解析到当前靶机 IP。每道专项 Challenge 都从靶机初始状态开始，不依赖其他 Challenge 的完成结果。

~~~quiz
title: 获取社区应用服务的 Flag
kind: flag
prompt: |
  提交社区应用服务阶段对应的完整 Flag。
answer: "TTP{yrx2zzy32um3ibat}"
match: trim
hint: 比较业务中的文件管理范围与其他服务使用的资源。
~~~
