---
category: Web Security
tags:
  - PDFKit
  - Command Injection
  - CVE-2022-25765
summary: 网页转 PDF 服务接收访客提交的地址。检查转换组件如何处理这个 URL。
level: easy
lab: precious
---

# Precious

这项在线服务接收网页地址，并返回生成的 PDF。请先完成一次正常转换，再检查生成文件中的组件信息，确认服务端使用的转换工具及其版本。

**访问入口：** http://<靶机IP>:8080/

本题无需 hosts 映射。只考察 PDF 转换服务的命令执行边界，提交应用运行账户 `ruby` 可读取的 Web Flag；不要求 SSH 凭据恢复或 Root 提权。

~~~quiz
title: 获取 PDF 转换服务的 Flag
kind: flag
prompt: |
  利用网页转 PDF 功能中的输入处理缺陷，读取应用运行账户持有的完整 Flag。
answer: "TTP{aaaaaaaaaaaaaaaa}"
match: trim
hint: |
  先提交一个正常可访问的网页并下载生成的 PDF。使用 exiftool 或 pdfinfo 查看 Creator 字段，确认 PDFKit 的具体版本。再对照该版本的 URL 处理逻辑，检查用户提交的 URL 是否被安全地传递给 wkhtmltopdf，以及特殊字符是否可能被 shell 解释。
~~~
