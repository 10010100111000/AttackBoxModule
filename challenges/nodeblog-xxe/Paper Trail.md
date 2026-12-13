---
category: Web Security
tags:
  - XXE
summary: "作者想把过去写的文章搬进新博客。"
level: medium
lab: nodeblog
---

# 文章导入

NodeBlog 的读者可以浏览公开文章。作者登录后，既可以在线撰稿，也可以把已有文章导入博客。

访问入口为 `http://<靶机IP>:5000/`。

```quiz
title: 员工笔记
kind: flag
prompt: |
  提交编辑区员工笔记正文中的完整 Flag。
answer: "TTP{y6txbhboebhld66l}"
match: trim
```

```quiz
title: 最终提交 · 文章导入结果
kind: flag
prompt: |
  提交文章导入结果中的完整 Flag。
answer: "TTP{fdfh3urqvpj35dcd}"
match: trim
```
