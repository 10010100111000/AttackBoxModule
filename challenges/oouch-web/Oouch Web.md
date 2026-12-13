---
category: Web Security
tags:
  - OAuth
  - CSRF
  - Account Linking
summary: Oouch 社区平台允许成员连接外部身份服务。评估这项集成功能，确认账户关联操作是否始终由正确的用户会话发起。
level: hard
lab: oouch
---

# Oouch Web

Oouch Community Services 为成员提供账户管理、外部身份连接和消息反馈功能。平台近期希望确认，外部身份集成是否会让一个账户的操作影响其他成员的账户安全。

请从公开服务开始调查，评估身份连接流程及其相关的用户交互。最终目标是访问平台受保护的管理资料，并取得其中的 Flag。

**访问入口：** `http://<靶机IP>:5000/`

为正常使用站点，请在攻击机的 hosts 文件中将靶机 IP 映射到以下两个名称：

```text
<TARGET_IP> consumer.oouch.trytopwn.test
<TARGET_IP> authorization.oouch.trytopwn.test
```

~~~quiz
title: 识别公开应用组件
kind: question
prompt: |
  FTP 公共说明文件指出，负责成员门户的 Web 框架是什么？提交标准产品名称。
answer: "Flask"
match: ignore-case
hint: |
  先检查公开文件传输服务提供的项目说明，区分成员门户与身份授权服务。
~~~

~~~quiz
title: 确认身份连接回调
kind: question
prompt: |
  成员门户处理外部身份连接结果的 HTTP 路径是什么？提交以斜杠开头的路径。
answer: "/oauth/connect/token"
match: trim
hint: |
  在浏览器中启动外部账户连接，并检查授权服务返回到成员门户的请求 URL。
~~~

~~~quiz
title: 识别 OAuth 请求状态参数
kind: question
prompt: |
  OAuth 授权请求中，用于将授权响应与最初发起请求的用户会话关联、并防止跨站请求伪造的标准参数是什么？
answer: "state"
match: trim
hint: |
  检查授权请求的查询参数，并结合 OAuth 2.0 中用于请求关联与 CSRF 防护的参数定义。
~~~

~~~quiz
title: 获取管理员资料区的 Flag
kind: flag
prompt: |
  提交管理员资料区中显示的完整 Flag。
answer: "TTP{2b5d7f901a3c6e8f}"
match: trim
~~~
