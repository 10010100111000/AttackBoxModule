---
category: Web Security
tags:
  - File Upload
  - File Write
summary: "同一份扫描结果，换张样式表就能得到不同的报告。"
level: medium
lab: conversor
---

# 报告转换

Conversor 把 XML 格式的扫描结果整理成便于阅读的 HTML 报告。用户可以上传自己的样式表，决定报告的版式。

访问入口为 `http://<靶机IP>/`。

```quiz
title: 报告转换账户
kind: flag
prompt: |
  提交负责生成 HTML 报告的服务账户的完整 Flag。
answer: "TTP{8ed9639b8ffe90ce}"
match: trim
hint: 结合站点公开的项目资料，观察输入文件与生成报告之间的关系。
```
