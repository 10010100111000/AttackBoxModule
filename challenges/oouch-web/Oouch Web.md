---
category: Web Security
tags:
  - CSRF
  - OAuth
summary: Oouch 的社区门户支持外部身份登录，管理员也会处理成员提交的站内消息。检查普通成员能否借助这些功能访问管理员专属资料。
level: hard
lab: oouch
---

# Oouch Web

Oouch Community Services 为成员提供账户管理和外部身份登录功能。成员可以将 Authorization 中的身份连接到 Consumer 账户，也可以通过社区门户向管理员提交消息。

请从公开服务开始，了解 Oouch 的账户与身份服务如何协作，并取得管理员专属资料区的访问权限，提交其中显示的 Flag。

**访问入口：** Consumer（5000/tcp）和 Authorization（8000/tcp）。

为使两个 Web 应用之间的跳转正常工作，请在攻击机的 hosts 文件中将靶机 IP 分别映射到 `consumer.oouch.test` 和 `auth.oouch.test`。

~~~text
<TARGET_IP> consumer.oouch.test auth.oouch.test
~~~

~~~quiz
title: Consumer 账户关联请求的状态参数
kind: question
prompt: |
  Consumer 发起 OAuth 账户关联时，授权请求使用哪个参数携带随机状态值？
answer: "state"
match: trim
hint: |
  在 Consumer 的账户关联页面启动授权，检查跳转到 Authorization 时的查询参数。
~~~

~~~quiz
title: 账户关联结果的回调路径
kind: question
prompt: |
  Authorization 完成授权后，Consumer 用于接收账户关联结果的回调路径是什么？
answer: "/oauth/connect/token"
match: trim
hint: |
  检查授权请求中的 redirect_uri。注意区分账户关联回调与 OAuth 登录回调。
~~~

~~~quiz
title: 管理员处理成员提交内容的功能
kind: question
prompt: |
  Consumer 中哪个功能会将成员提交的消息交由管理员处理？
answer: "Contact"
match: trim
hint: |
  登录 Consumer，浏览成员可以使用的消息提交功能，并观察提交后的页面说明。
~~~

~~~quiz
title: 账户关联漏洞类型
kind: question
prompt: |
  如果攻击者能够诱导管理员浏览器在管理员已登录的状态下执行攻击者准备的账户关联请求，这类漏洞属于哪一种 Web 攻击？
answer: "CSRF"
match: trim
hint: |
  关注请求由谁准备、由谁的会话执行，以及操作是否改变了账户关联状态。
~~~

~~~quiz
title: 管理员专属资料区中的 Flag
kind: flag
prompt: |
  取得管理员专属资料区的访问权限后，提交页面中显示的完整 Flag。
answer: "TTP{2b5d7f901a3c6e8f}"
match: trim
hint: |
  普通成员无法直接访问该区域。先理解 Consumer 如何处理外部身份关联，再检查管理员可访问的资料页面。
~~~
