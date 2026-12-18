---
category: Web Security
tags:
  - NoSQLi
  - XXE
summary: "编辑团队通过文章导入流程整理外部草稿。导入内容会经过哪些处理？"
level: medium
lab: nodeblog
---

NodeBlog 的编辑团队会通过文章导入流程整理外部草稿。

请先完成作者访问阶段，再评估导入功能对文章内容的处理方式，并确认是否有超出预期的信息被带入编辑页面。

**访问入口：** http://<靶机 IP>:5000/

本挑战会重新考核作者访问阶段，并在此基础上继续检查文章导入流程。

```quiz
title: Flag 01 — Staff Notes Review
kind: flag
prompt: |
  重新完成作者访问阶段，提交受限内容中保存的完整 Flag。
answer: "TTP{y6txbhboebhld66l}"
match: trim
hint: |
  从公开登录页重新开始。检查登录接口如何处理 JSON 数据类型，并确认密码字段是否始终被当作字符串。
```

```quiz
title: Flag 02 — Import Result
kind: flag
prompt: |
  完成文章导入流程的评估，提交其中保存的第二枚完整 Flag。
answer: "TTP{fdfh3urqvpj35dcd}"
match: trim
hint: |
  使用正常文章 XML 观察导入结果，再检查 XML 文档类型声明和外部实体的处理方式。关注实体内容是否可能来自 XML 文档以外的资源。
```
