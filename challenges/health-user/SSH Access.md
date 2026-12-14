---
category: Linux Fundamentals
tags:
  - SSH
  - Credential Reuse
summary: 从公开业务与主机服务中发现的线索，是否能帮助你取得这台 Linux 主机的普通用户访问权限？
level: medium
lab: health
---

# SSH Access

Health Monitoring Tool 为运维人员提供 URL 检查和 Webhook 通知功能。请从分配的靶机初始状态开始，自行侦察对外服务与业务入口，调查监控应用、主机服务和账户之间的关系，取得普通 Linux 用户的访问权限。题面不预先提供域名、端口清单、SSH 服务信息或已有账户凭据。

~~~quiz
title: Retrieve the internal application's Flag
kind: flag
prompt: |
  提交从内部应用数据中取得的完整 Flag。
answer: "TTP{j6jijotrg24frqx2}"
match: trim
hint: |
  从实际发现的公开业务入口入手，检查 URL 监控功能能够访问的数据，以及它返回的内容。
~~~

~~~quiz
title: Retrieve the Linux user's Flag
kind: flag
prompt: |
  提交普通 Linux 用户对应的完整 Flag。
answer: "TTP{pp6pe5nie54g4cpa}"
match: trim
hint: |
  取得主机普通用户访问权限后，确认当前账户身份，并检查该账户能够读取的个人文件。
~~~
