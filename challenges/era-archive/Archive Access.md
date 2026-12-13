---
summary: "项目结束后，旧版设计稿还保存在文件平台上。"
level: easy
lab: era
---

# 项目归档

Era 工作室的设计师在官网展示作品，通过文件平台交付设计稿。项目成员可以在平台上管理自己的文件。

网站使用 HTTP，端口为 `80`。

将靶机 IP 同时映射到 `era.test` 和 `file.era.test`：前者是工作室官网，后者是文件平台。

```text
<TARGET_IP> era.test file.era.test
```

~~~quiz
title: 项目归档
kind: flag
prompt: |
  提交归档文件中保存的完整 Flag。
answer: "TTP{4rht22etlbor44mu}"
match: trim
hint: 比较文件展示的业务范围与实际可访问范围。
~~~
