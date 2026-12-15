---
category: Web Security
tags:
  - NoSQLi
  - XXE
  - Insecure Deserialization
summary: 从作者访问、文章导入到应用会话，完成一次博客平台的完整 Web 安全评估。
level: hard
lab: nodeblog
---

请对 NodeBlog 进行一次完整的 Web 安全评估。从公开博客开始，检查作者访问、文章导入和应用会话处理，并完成各阶段目标。

**访问入口：** http://<TARGET_IP>:5000/

本挑战包含三个连续的 Web 阶段。所有目标均通过 TCP 5000 的 Web 服务完成；本 Lab 不包含 SSH 或 Linux root 阶段。

```quiz
title: Flag 01 — Authentication Review
kind: flag
prompt: |
  完成作者访问阶段，提交受限内容中保存的完整 Flag。
answer: "TTP{y6txbhboebhld66l}"
match: trim
hint: |
  先从公开登录页开始，检查 JSON 登录请求中密码字段的数据类型，以及后端构造数据库查询的方式。
```

```quiz
title: Flag 02 — Import Result Review
kind: flag
prompt: |
  完成文章导入流程的评估，提交第二枚完整 Flag。
answer: "TTP{fdfh3urqvpj35dcd}"
match: trim
hint: |
  检查文章 XML 导入功能使用的解析器配置。留意 DTD、外部实体和实体替换选项。
```

```quiz
title: Flag 03 — Application Access
kind: flag
prompt: |
  完成应用会话处理阶段，提交 Web 应用运行账户持有的完整 Flag。
answer: "TTP{6umc5yaco3okvtmu}"
match: trim
hint: |
  结合前一阶段取得的应用源码，追踪 auth Cookie 的解析、反序列化和签名校验顺序。重点检查危险操作是否发生在验证之前。
```
