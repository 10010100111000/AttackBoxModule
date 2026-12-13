---
category: Web Security
tags:
  - NoSQLi
  - XXE
  - Insecure Deserialization
summary: "一篇文章从作者工作区走到公开页面，要经过哪些环节？"
level: hard
lab: nodeblog
---

# 博客管理

NodeBlog 的读者可以浏览公开文章。作者登录后，既可以在线撰稿，也可以把已有文章导入博客。

访问入口为 `http://<靶机IP>:5000/`。

```quiz
title: 员工笔记
kind: flag
prompt: |
  提交员工笔记中的完整 Flag。
answer: "TTP{y6txbhboebhld66l}"
match: trim
```

```quiz
title: 文章导入结果
kind: flag
prompt: |
  提交文章导入结果中的完整 Flag。
answer: "TTP{fdfh3urqvpj35dcd}"
match: trim
```

```quiz
title: 最终提交 · 应用账户
kind: flag
prompt: |
  提交应用账户持有的完整 Flag。
answer: "TTP{6umc5yaco3okvtmu}"
match: trim
```
