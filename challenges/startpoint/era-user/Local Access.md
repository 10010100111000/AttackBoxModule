---
summary: 利用管理员文件预览与 PHP 扩展的真实流包装器，获得本地普通用户身份。
level: medium
lab: era
---

# Local Access

## 实验访问

使用实验环境分配的目标 IP，在攻击盒子 `/etc/hosts` 中添加 `<目标IP> era.test file.era.test`。访问 Web 入口 `http://era.test/` 和文件平台 `http://file.era.test/`；FTP 位于同一目标的 TCP 21 端口。这是仅供实验使用的域名，不需要查询公网 DNS。

## 场景

管理员可以通过文件预览功能查看已上传的文件。服务器还启用了用于内部连接的 PHP SSH2 扩展。

## 任务

分析预览组件如何构建文件资源地址，借助内部 SSH 服务以普通用户身份读取 User Flag。

~~~quiz
title: Local Access Flag
kind: flag
prompt: |
  分析预览组件如何构建文件资源地址，借助内部 SSH 服务以普通用户身份读取 User Flag。
answer: "TTP{4t5ieypauufs2rbt}"
match: trim
hint: 检查源码里 format 参数和 fopen 的拼接方式。某些 PHP 扩展会注册额外的流包装器。
~~~
