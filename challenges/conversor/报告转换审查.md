---
category: Web Security
tags:
  - XSLT Injection
  - Path Traversal
summary: 扫描报告转换服务允许用户提交 XML 与样式表，请评估文件处理流程的安全边界。
level: medium
lab: conversor
---

Conversor 用于将 Nmap XML 扫描结果转换为 HTML 报告。请从公开网站开始，检查报告生成流程中用户提供的数据如何影响转换结果，并提交应用运行账户可读取的完整 Flag。

**访问入口：** `http://<靶机 IP>:80/`

~~~quiz
title: XSLT 转换器的供应商
kind: question
prompt: |
  报告转换功能实际使用的 XSLT 处理器供应商名称是什么？
answer: "libxslt"
match: trim
hint: |
  从转换结果或处理器公开的系统属性中核对实现信息。
~~~

~~~quiz
title: 应用运行账户的访问标记
kind: flag
prompt: |
  请提交报告转换服务运行账户能够读取的完整 Flag。
answer: "TTP{8ed9639b8ffe90ce}"
match: trim
hint: |
  检查报告转换流程的文件处理边界，并确认服务进程能够访问的资源。
~~~
