---
summary: 从猫咪比赛网站的公开业务开始，贯通管理员审核、员工账户与内部项目审阅流程。
level: hard
lab: cat
---

# Cat

The Best Cat Competition has invited an external security review. Begin with its public registration and submission workflow, then follow the evidence into staff operations and the internal project-review service.

**Access:** http://cat.trytopwn.test/

Add the target IP and \`cat.trytopwn.test\` to your hosts file before opening the site.

~~~quiz
title: Cat — Web Flag
kind: flag
prompt: |
  完成公开网站的管理员审核与 Web 服务端利用，提交 Web Flag。
answer: "TTP{cat_web_placeholder}"
match: trim
~~~

~~~quiz
title: Cat — User Flag
kind: flag
prompt: |
  继续调查数据库凭据与 Apache 日志，取得员工 SSH 访问权限并提交 User Flag。
answer: "TTP{cat_user_placeholder}"
match: trim
~~~

~~~quiz
title: Cat — Root Flag
kind: flag
prompt: |
  完成内部 Gitea 项目审阅链，取得 root 权限并提交 Root Flag。
answer: "TTP{cat_root_placeholder}"
match: trim
~~~
