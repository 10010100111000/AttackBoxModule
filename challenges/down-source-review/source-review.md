---
category: Web Security
tags:
  - SSRF
summary: 网络监控网站允许访客检查站点状态，服务端返回的内容可能超出正常业务所需。
level: easy
lab: down
---

# 文件访问审查

## 场景

**访问入口：** `http://<靶机IP>:80/`

网络监控网站允许用户提交 URL 检查站点状态。请从公开业务开始，评估服务端处理用户输入和返回检测结果的方式。

## 任务

检查站点检测功能的安全边界，并提交通过本题取得的文件访问标记。

~~~quiz
title: 文件读取标记
kind: flag
prompt: |
  利用网站提供的 URL 检测功能读取目标本地资源，并提交取得的完整 Flag。
answer: "TTP{ucbewcjjwwqxedu3}"
match: trim
hint: |
  比较正常链接检测与其他输入形式下的响应内容，留意返回结果是否包含目标主机上的数据。
~~~
