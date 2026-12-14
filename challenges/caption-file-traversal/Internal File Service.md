---
category: Web Security
tags:
  - SSRF
  - Path Traversal
summary: "服务台提供了一个统一的日志下载入口。运维人员认为，内部文件服务只能返回公开的日志目录。"
level: hard
lab: caption
---

# Internal File Service

Caption Networks 将部分运维文件交由内部文件服务保存。客户门户提供统一的日志下载功能，方便主管在不登录服务器的情况下查看审计资料。

请从公开门户开始调查文件下载流程，验证内部文件服务的访问边界，并取得运维账户持有的证明。

**访问入口：**
- Caption Portal：`http://<靶机IP>:80/`。如收到重定向，请根据 `Location` 响应头识别并解析目标主机名。
- GitBucket：`http://<靶机IP>:8080/`

~~~quiz
title: 获取运维账户的 Flag
kind: flag
prompt: |
  提交 Caption Networks 运维账户持有的完整 Flag。
answer: "TTP{h5n2w7c4p6x3m7kd}"
match: trim
~~~
