---
category: Web Security
tags:
  - Web
  - Credential Disclosure
summary: Reset 的旧管理门户仍保留着账户恢复入口。请从登录页面开始，检查这套管理门户是否还值得信任。
level: easy
lab: reset
---

# Admin Login

Reset 的维护人员留下了一套旧管理门户。最近一次交接只提到“账户恢复功能仍然可用”，除此之外没有留下说明。

请从门户入口开始完成检查，并提交管理面板中的维护参考记录。

访问入口：http://reset.trytopwn.test/

将分配的实例 IP 映射到 hosts：`<靶机 IP> reset.trytopwn.test`。

~~~quiz
title: 管理面板中的维护参考记录
kind: flag
prompt: |
  提交成功进入管理面板后取得的完整维护参考标记。
answer: "TTP{reset_admin_dashboard_8b4f2d9a}"
match: trim
hint: |
  先正常使用登录页面提供的账户恢复功能，再检查管理面板中的交接信息。
~~~
