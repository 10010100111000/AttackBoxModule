---
category: Web Security
tags:
  - CSRF
  - OAuth
summary: Oouch 的成员可以把外部 Authorization 身份关联到 Consumer 账户。管理员会打开成员提交的消息链接；调查这两个流程之间的信任关系，确认能否让管理员替你完成账户关联。
level: hard
lab: oouch
---

## 任务：审查 Oouch 的外部账户关联流程

Oouch Community Services 正在测试新的外部身份登录功能。成员可以在 Consumer 中连接 Authorization 账户，之后使用该身份登录 Consumer。与此同时，管理员会定期处理 Contact 收到的成员消息，并打开消息中提交的链接。

你受委托对这套流程进行安全评估。请使用自己注册的 Consumer 和 Authorization 账户完成测试，不要依赖预置的管理员凭据。

**任务目标**

1. 分别注册并登录两个应用，梳理 Consumer 发起外部账户关联时的授权与回调流程。
2. 检查账户关联结果是否确实绑定到发起操作的成员会话。
3. 评估 Contact 消息处理流程是否会让管理员在自己的登录状态下访问成员提交的链接。
4. 验证上述流程能否影响管理员的 Consumer 账户。
5. 在取得管理员访问权限后，打开 Documents，找到内部安全审查记录，并提交其中的 Flag。

本题到取得管理员 Documents 中的 Flag 为止，不要求进行 SSH 登录或主机权限提升。

先将靶机 IP 分别映射到 `consumer.oouch.test` 和 `auth.oouch.test`。

- Consumer：`http://consumer.oouch.test:5000/`
- Authorization：`http://auth.oouch.test:8000/`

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
title: 管理员内部安全审查记录
kind: flag
prompt: |
  取得管理员 Documents 访问权限后，打开内部安全审查记录，提交页面中显示的完整 Flag。
answer: "TTP{2b5d7f901a3c6e8f}"
match: trim
hint: |
  Documents 仅对管理员开放。先验证账户关联流程是否能改变管理员当前关联的外部身份，再检查该页面中的内部记录。
~~~
