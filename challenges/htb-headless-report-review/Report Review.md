---
summary: "客服人员需要处理访客的支持请求，请审查这条业务流程的身份边界。"
level: medium
lab: htb-headless
---

Headless 支持团队会处理访客请求，并使用内部功能开展日常工作。请从分配的靶机初始状态开始，自行侦察对外服务并识别公开支持入口，审查访客资料与内部操作之间的权限边界，最终取得主机普通用户访问权限。题面不预先提供域名、端口清单或已有会话。

~~~quiz
title: 获取主机普通用户的 Flag
kind: flag
prompt: |
  提交主机普通用户阶段对应的完整 Flag。
answer: "TTP{aaaaaaaaaaaaaaaa}"
match: trim
hint: 观察请求资料在不同身份之间的流转与使用方式。
~~~
