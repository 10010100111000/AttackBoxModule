---
category: Linux Privilege Escalation
tags:
  - SSH
summary: The platform's deployment access still needs its final security review.
level: medium
lab: principal
---

Start from the public Principal portal on a fresh target. Repeat the administrator access and deployment-account investigation, then review the permissions and trust boundaries available to the deployment account. The Root Challenge does not depend on the Web or User Challenge completion records or a pre-existing shell.

**Access:** `http://<靶机IP>:8080/` (HTTP/8080). The SSH foothold must be established through the public application path.

~~~quiz
title: Principal Root Flag
kind: flag
prompt: |
  Submit the complete Flag associated with the system administrator stage.
answer: "TTP{r6n3q7v2m5c4p7x2}"
match: trim
hint: |
  登录部署账户后，检查当前组成员身份及可读取的系统配置。关注 sshd 是否信任用户证书颁发机构，以及 CA 私钥的实际属主、组和读取权限。
~~~
