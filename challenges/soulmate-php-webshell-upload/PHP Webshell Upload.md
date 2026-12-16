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

**初始访问入口：** `http://<靶机 IP>:80/`。Nginx 默认虚拟主机直接提供社区主站，无需预先配置 hosts。文件门户使用独立虚拟主机，请从初始入口和可访问服务中自行发现其主机名；确认后再按需将发现的名称映射到同一靶机 IP。不要预先假定或添加未发现的子域名。

~~~quiz
title: 获取社区应用服务的 Flag
kind: flag
prompt: |
  提交社区应用服务阶段对应的完整 Flag。
answer: "TTP{yrx2zzy32um3ibat}"
match: trim
hint: 比较业务中的文件管理范围与其他服务使用的资源。
~~~
