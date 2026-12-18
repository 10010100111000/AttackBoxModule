---
category: Linux Fundamentals
tags:
  - Information Disclosure
  - File Upload
  - Credential Reuse
  - SSH
summary: 从 Dog Blog 的公开部署信息恢复普通 Linux 账户访问，验证网站服务与主机账户之间的凭据边界。
level: easy
lab: dog
---

# User Access

Dog Blog 即将交由新的维护人员接手。交接资料并不完整，网站部署信息与主机账户之间的关系也需要重新核对。

~~~quiz
title: Web Flag
kind: flag
prompt: |
  提交 Web 服务阶段取得的完整 Flag。
answer: "TTP{giem5zadfcb5gg7a}"
match: trim
hint: |
  从目标主机公开服务开始，检查网站部署资料和应用账户的访问边界。
~~~

~~~quiz
title: User Flag
kind: flag
prompt: |
  取得目标 Linux 普通用户权限，提交该用户主目录中的 `user.txt` 完整 Flag。
answer: "TTP{lpbakw25gsygmukl}"
match: trim
hint: 注意网站配置、历史部署资料与主机账户之间是否复用了同一组凭据。
~~~
