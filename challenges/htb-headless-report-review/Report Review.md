---
summary: 调查支持请求中的请求头回显，以及管理员浏览器审查报告时的信任边界。
level: medium
lab: htb-headless
---

# Report Review

## 场景

支持团队会检查被标记的请求。报告页面会展示原始请求信息，而管理员浏览器会自动打开新报告。

## 任务

从正常支持请求开始，调查 User-Agent 如何进入报告页面。利用真实的管理员浏览器审查流程取得管理会话，再通过系统报告功能执行命令，提交 User Flag。

~~~quiz
title: Report Review
kind: flag
prompt: |
  利用管理员浏览器对报告内容的处理方式取得管理会话，并进一步利用系统报告功能取得 Web 服务账户的 User Flag。
answer: "TTP{aaaaaaaaaaaaaaaa}"
match: trim
hint: 不要只检查 message 字段。观察服务端记录并渲染了哪些请求头，以及浏览器会以什么身份打开报告。
~~~
