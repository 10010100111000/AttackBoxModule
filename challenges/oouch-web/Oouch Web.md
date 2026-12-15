---
category: Web Security
tags:
  - OAuth
  - CSRF
summary: Oouch 社区平台提供第三方身份关联功能。检查账户连接流程是否存在安全问题，以及它是否可能影响其他用户的账户。
level: hard
lab: oouch
---

# Oouch Web

Oouch 是一个提供成员账户和外部身份登录功能的社区平台。成员可以将第三方身份关联到现有账户，管理员也会处理用户提交的反馈。

从公开 Web 入口开始，调查身份连接流程，判断账户关联操作是否可能被滥用，并尝试访问受保护的管理资料。

**访问入口：** http://<靶机IP>:5000/

本题只要求完成 Consumer 账户关联与管理员资料访问阶段。目标是取得 Web Flag，不要求 SSH 登录或 Linux 提权。

~~~quiz
title: 确认身份连接回调
kind: question
prompt: |
  成员门户处理外部身份连接结果的 HTTP 路径是什么？提交完整路径。
answer: "/oauth/connect/token"
match: trim
hint: |
  从个人资料页进入 OAuth Connections，启动连接流程。观察 Consumer 返回的重定向地址，并检查其中的 redirect_uri。
~~~

~~~quiz
title: 识别 OAuth 请求状态参数
kind: question
prompt: |
  OAuth 授权请求中，用于关联授权请求与回调、防止跨站请求伪造的标准参数是什么？
answer: "state"
match: trim
hint: |
  检查发起授权请求时生成的随机参数，并比较授权服务返回的回调是否验证了它与原始浏览器会话的关系。
~~~

~~~quiz
title: 获取管理员资料区的 Flag
kind: flag
prompt: |
  提交管理员资料区中显示的完整 Flag。
answer: "TTP{2b5d7f901a3c6e8f}"
match: trim
hint: |
  关注账户关联回调是否验证 state，以及 Contact 表单提交的链接由谁访问。确认外部身份最终关联到了哪个本地 Consumer 账户，再检查该账户能够访问的资料页面。
~~~
