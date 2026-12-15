---
category: Web Security
tags:
  - Path Traversal
  - File Read
summary: 文档站点提供项目示例下载。检查下载接口是否只能读取预期目录中的文件。
level: medium
lab: previous
---

# Download Review

PreviousJS 文档站点提供项目示例下载。维护团队认为下载接口只会返回示例目录中的文件。请从公开站点开始，重新检查文档访问边界，再验证下载接口是否严格限制了文件路径。

**访问入口：** http://previous.test/

将 `previous.test` 解析到靶机 IP。本题从全新靶机开始，不依赖 Docs Access Challenge 的完成记录或已取得的会话；只提交 File Flag，不要求 SSH 登录。

~~~quiz
title: 获取下载服务的 Flag
kind: flag
prompt: |
  利用下载接口的路径处理缺陷，读取并提交完整 File Flag。
answer: "TTP{6vmfoel4dhdxijrn}"
match: trim
hint: |
  先重新检查受保护的 Examples 页面和正常下载请求。观察 example 参数如何进入文件路径，比较普通文件名与包含目录跳转的相对路径会得到什么响应。
~~~
