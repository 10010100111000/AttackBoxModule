---
summary: "文件平台如何区分项目成员？"
level: medium
lab: era
---

# 成员身份

Era 工作室的设计师在官网展示作品，通过文件平台交付设计稿。项目成员可以在平台上管理自己的文件。

网站使用 HTTP，端口为 `80`。

将靶机 IP 同时映射到 `era.test` 和 `file.era.test`：前者是工作室官网，后者是文件平台。

```text
<TARGET_IP> era.test file.era.test
```

~~~quiz
title: 文件平台管理员
kind: flag
prompt: |
  提交文件平台管理区内的完整 Flag。
answer: "TTP{v474xfgkr6kn7sou}"
match: trim
hint: 观察账户维护操作与身份之间的关联。
~~~
