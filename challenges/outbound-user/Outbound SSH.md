---
category: Linux Fundamentals
tags:
  - SSH
summary: "邮件往来中涉及哪些员工的日常工作？"
level: easy
lab: outbound
---

# 员工账户

Outbound 的员工通过网页邮箱处理日常往来。邮件里既有同事间的工作交接，也有发给支持团队的请求。

访问入口为 `http://mail.outbound.test/`。请在本机 `hosts` 文件中将该域名映射到靶机 IP。

~~~quiz
title: 邮件审计记录
kind: flag
prompt: |
  提交邮件审计记录中的完整 Flag。
answer: "TTP{4uckdd2bwoek2h67}"
match: trim
~~~

~~~quiz
title: 邮箱迁移记录
kind: flag
prompt: |
  提交邮箱迁移记录中的完整 Flag。
answer: "TTP{ukazt5koihnwrw3v}"
match: trim
~~~

~~~quiz
title: 最终提交 · 普通用户
kind: flag
prompt: |
  提交普通用户持有的完整 Flag。
answer: "TTP{ie36nxbueaxhz7he}"
match: trim
~~~
