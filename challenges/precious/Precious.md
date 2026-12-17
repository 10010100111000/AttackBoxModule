---
category: Web Security
tags:
  - Command Injection
summary: 网页转 PDF 服务接收访客提交的地址。检查转换组件如何处理这个 URL。
level: easy
lab: precious
---

# Precious

这项在线服务接收访客提交的网页地址，并返回生成的 PDF。先完成一次正常转换，再检查生成文件的元数据，确认服务端使用的转换组件及其版本。

**访问入口：** http://<靶机IP>:8080/

~~~quiz
title: 获取 PDF 转换服务的 Flag
kind: flag
prompt: |
  利用网页转 PDF 功能中的输入处理缺陷，读取应用运行账户持有的完整 Flag。
answer: "TTP{rykn2dtsvalupc2j}"
match: trim
hint: |
  先提交一个正常可访问的网页并检查生成 PDF 的元数据，确认转换组件及其版本。再观察用户提交的 URL 如何传递给转换进程，以及特殊字符在执行链路中如何被解释。
~~~
