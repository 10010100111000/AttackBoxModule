---
category: Web Security
tags:
  - Command Injection
summary: 网页转 PDF 服务为访客生成文件，请确认这项处理业务的访问范围。
level: easy
lab: precious
---

这项在线服务接收网页地址，并返回生成的 PDF。请先完成正常转换，了解服务收到什么、生成什么，再核对应用能够接触的资源是否超出业务需要。

本题只考察应用服务阶段，提交对应的 Web Flag。

```quiz
title: 网页转 PDF 服务的运行账户
kind: flag
prompt: |
  请提交运行网页转 PDF 服务的账户持有的完整 Flag。
answer: "TTP{aaaaaaaaaaaaaaaa}"
match: trim
hint: 留意正常生成文件中能够观察到的应用信息。
```
