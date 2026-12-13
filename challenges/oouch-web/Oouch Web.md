---
category: Web Security
tags:
  - CSRF
  - OAuth
summary: Oouch 社区允许成员把外部身份关联到本地账户，管理员也会处理成员提交的消息。一次账户关联操作可能影响并非由提交者控制的账户。
level: hard
lab: oouch
---

Oouch Community Services 由成员门户和独立身份服务组成。成员可以在 Consumer 管理个人资料，并连接 Authorization 中的外部账户；管理员会处理成员通过 Contact 提交的消息。

请注册自己的 Consumer 和 Authorization 账户，检查账户关联与管理员消息处理流程。最终取得管理员 Documents 页面中的 security_review.txt 内容，并提交其中的完整 Flag。

先将靶机 IP 分别映射到 `consumer.oouch.test` 和 `auth.oouch.test`。

Consumer： `http://consumer.oouch.test:5000/`
Authorization： `http://auth.oouch.test:8000/`

~~~quiz
title: Consumer 账户关联请求中的状态参数
kind: question
prompt: |
  Consumer 发起 OAuth 账户关联时，授权请求使用哪个参数携带随机状态值？
answer: "state"
match: trim
hint: |
  在 Consumer 的账户关联页面启动授权，检查跳转到 Authorization 时的完整查询参数。
~~~

~~~quiz
title: Consumer 接收账户关联结果的回调路径
kind: question
prompt: |
  Authorization 完成授权后，Consumer 用于接收账户关联结果的回调路径是什么？
answer: "/oauth/connect/token"
match: trim
hint: |
  检查授权请求中的 redirect_uri，区分账户关联回调与 OAuth 登录回调。
~~~

~~~quiz
title: 管理员处理成员消息的入口
kind: question
prompt: |
  Consumer 中哪个功能会把成员提交的消息交由管理员处理？
answer: "Contact"
match: trim
hint: |
  浏览已登录成员可以使用的消息提交功能，观察提交后的处理说明。
~~~

~~~quiz
title: 账户关联回调缺失的漏洞类型
kind: question
prompt: |
  攻击者将自己控制的 OAuth 授权结果提交给管理员会话，导致管理员账户被关联到攻击者身份。这类漏洞属于哪一种 Web 攻击？
answer: "CSRF"
match: trim
hint: |
  关注受害者浏览器在未主动发起该账户关联操作时，仍被诱导完成了有状态变更的请求。
~~~

~~~quiz
title: 管理员 Documents 中的安全审查资料
kind: flag
prompt: |
  请提交管理员 Documents 页面中 security_review.txt 保存的完整 Flag。
answer: "TTP{2b5d7f901a3c6e8f}"
match: trim
hint: |
  关注外部身份与 Consumer 本地账户的关联结果，再检查管理员专用的 Documents 页面。
~~~
