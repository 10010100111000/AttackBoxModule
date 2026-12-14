---
category: Web Security
tags:
  - NoSQLi
  - Authentication Bypass
summary: A new employee needs to complete onboarding and access the private reference associated with their account.
level: hard
lab: overgraph
---

A new employee's account is ready for onboarding, but the normal process has not completed. Review the company portal and complete the account setup. Retrieve the private reference associated with the newly created workspace account.

**Initial entry:** http://<TARGET_IP>:80/. Inspect the public page, its source and normal browser requests to identify the application and any required API hostnames. Resolve only hostnames observed in actual responses or requests; do not assume internal service names in advance.

~~~quiz
title: Onboarding Reference
kind: flag
prompt: |
  完成当前账户的注册，并从该账户收到的业务消息中取得完整 Flag。
answer: "TTP{a7m2k5q3p6x4v2zc}"
match: trim
~~~
