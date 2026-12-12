---
category: Web Security
tags:
  - LFI
summary: 检查网址检测服务能否接触不应公开的本地资料。
level: easy
lab: down
---

# Source Review

## 场景

网络监控网站允许用户提交 URL，服务器通过真实网络工具检查站点状态。

## 任务

判断工具能否访问服务器本地资源，通过文件读取找到对应的 File Read Flag。

~~~quiz
title: File Read Flag
kind: flag
prompt: |
  利用公开的 URL 检测功能读取目标上的 File Read Flag。
answer: "TTP{ucbewcjjwwqxedu3}"
match: trim
hint: 比较正常链接预览与其他输入情况下的业务反馈。
~~~
