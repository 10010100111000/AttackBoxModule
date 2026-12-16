---
category: Web Security
tags:
  - File Upload
summary: 求职者可以通过 Careers 页面提交简历。检查服务器如何处理收到的档案。
level: medium
lab: zipping
---

Zipping Watches 正在通过 Careers 页面招聘新成员。应聘者需要提交包含单份 PDF 简历的 ZIP 档案。

请从正常的简历提交流程开始，评估服务器处理档案的方式，并提交受影响业务数据中保存的 Flag。

**访问入口：** http://<TARGET_IP>:8080/

```quiz
title: Archive Exposure
kind: flag
prompt: |
  提交简历归档处理过程中可读取的完整 Flag。
hint: |
  上传流程只验证 ZIP 条目数量和文件扩展名。进一步检查归档条目携带的文件类型元数据，以及解压后发布到 uploads 目录的实际对象。
answer: "TTP{mp7ztqv52tvhweu6}"
match: trim
```
