---
summary: 利用文件查看接口中的 IDOR 与用户名响应差异，读取其他用户的 ODT 文档并发现泄露的管理员凭据。
level: easy
lab: nocturnal
---

# 场景

Nocturnal 提供团队文档上传和分享功能。你已经注册了普通账户，但还需要确认文件查看接口是否正确校验了文档所有者。

# 任务

比较不同 username 与 file 参数组合的响应，识别用户名枚举 oracle。找到 Amanda 的文档并下载，分析 ODT 内容，提交文档中给出的 Web Flag。

```quiz
title: Nocturnal File Access
kind: flag
prompt: 利用 IDOR 读取 Amanda 的共享文档，提交文档中的 TryToPwn Web Flag。
answer: "TTP{w5mphsxgy24woo6k}"
match: trim
hint: 对比一个不存在的用户名与一个存在但没有该文件的用户名，注意响应正文和状态码的差异。
```
