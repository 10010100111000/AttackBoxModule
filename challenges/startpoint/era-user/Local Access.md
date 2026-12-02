---
summary: 利用管理员文件预览与 PHP 扩展的真实流包装器，获得本地普通用户身份。
level: medium
lab: era
---

# Local Access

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
