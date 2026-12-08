---
category: Web Security
tags:
  - Mass Assignment
summary: Facts 的内容团队正在整理新站点的访问权限，请检查公开站点及其管理流程。
level: easy
lab: facts
---

Facts 是一个面向读者的知识网站。内容团队通过站点后台维护文章、用户资料与日常运营设置。近期团队正在进行一次权限与账户安全复核，希望确认普通注册用户是否只能执行其被允许的操作。

请从公开站点开始完成安全评估，按阶段提交验证结果，并最终取得 Facts 主机 User 阶段的 Flag。

访问入口：http://靶机IP/

~~~quiz
title: 获取 Facts 站点管理阶段的 Flag
kind: flag
prompt: |
  提交取得站点管理权限后获得的完整 Flag。
answer: "TTP{v3k7m2q6r5x4n2pa}"
match: trim
~~~

~~~quiz
title: 识别被越权修改的账户属性
kind: question
prompt: |
  在账户资料更新流程中，导致站点角色权限变化的用户模型属性字段是什么？
answer: "role"
match: trim
~~~

~~~quiz
title: 识别站点文件存储接口
kind: question
prompt: |
  Facts 的文件系统配置使用哪一种对象存储 API 兼容协议？
answer: "S3"
match: trim
~~~

~~~quiz
title: 找到内部存储 Bucket
kind: question
prompt: |
  保存内部身份材料的对象存储 Bucket 名称是什么？
answer: "internal"
match: trim
~~~

~~~quiz
title: 确认 SSH 登录身份
kind: question
prompt: |
  使用恢复的 SSH 身份材料登录后，当前 Linux 账户的用户名是什么？
answer: "trivia"
match: trim
~~~

~~~quiz
title: 获取 Facts 主机用户阶段的 Flag
kind: flag
prompt: |
  提交 Facts 主机 User 阶段对应的完整 Flag。
answer: "TTP{m7rrvtli7lemsgj2}"
match: trim
~~~
