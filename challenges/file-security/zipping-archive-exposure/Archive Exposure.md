---
summary: 调查求职简历上传功能，分析服务器如何处理压缩档案及其中的文件。
level: medium
lab: zipping
---

# 场景

Zipping Watches 正在通过 Careers 页面招聘新成员。应聘者需要提交包含单份 PDF 简历的 ZIP 档案。请从公开页面和正常上传流程开始，了解文件在服务器端的处理方式。

# 任务

调查文件处理流程，找到应用配置中的 Archive Audit 标记，并提交 Flag 01。

```quiz
title: Archive Exposure
kind: flag
prompt: |
  从正常的简历提交功能出发，调查服务器对档案内容的处理，取得应用配置中的标记并提交。
answer: "TTP{mp7ztqv52tvhweu6}"
match: trim
hint: 比较上传前的档案结构与服务器返回的文件链接，并观察该文件在 Web 服务中的实际表现。
```
