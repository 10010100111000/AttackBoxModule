---
category: Web Security
tags:
  - NoSQLi
  - XXE
  - Insecure Deserialization
summary: "NodeBlog 为作者提供文章编辑与草稿导入功能，请检查内容管理流程和应用身份验证之间的安全边界。"
level: hard
lab: nodeblog
---

NodeBlog 是一个社区博客平台，访客可以浏览公开文章，作者可以维护内容，编辑团队也会导入外部草稿。请从公开页面开始，评估平台内容管理与身份验证的安全边界。

**访问入口：** http://<靶机 IP>:5000/

完成对博客平台的整体安全评估，并提交本题要求的各项 Flag。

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
