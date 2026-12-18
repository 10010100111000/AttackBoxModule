---
category: Web Security
tags:
  - File Upload
summary: 求职者可以通过 Careers 页面提交简历。检查服务器如何处理收到的档案。
level: medium
lab: zipping
---

Zipping Watches 正在通过 Careers 页面招聘新成员。应聘者需要提交包含单份 PDF 简历的 ZIP 档案。

请从正常的简历提交流程开始，评估服务器处理档案的方式，并提交通过这一流程能够取得的 Flag。

**访问入口：** http://<TARGET_IP>:8080/

```quiz
title: Archive Exposure
kind: flag
prompt: |
  提交简历归档处理过程中可读取的完整 Flag。
hint: |
  先用正常简历确认归档提交与文件访问流程，再检查服务器对归档内容的信任边界，以及返回文件与原始提交之间的关系。
answer: "TTP{mp7ztqv52tvhweu6}"
match: trim
```
