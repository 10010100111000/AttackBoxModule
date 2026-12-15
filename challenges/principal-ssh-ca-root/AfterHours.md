---
category: Linux Privilege Escalation
tags:
  - SSH
summary: 部署主机的 SSH 证书信任边界需要完成最终安全审查。
level: medium
lab: principal
---

请从全新的 Principal 公开门户开始，重新完成管理员访问与部署账户调查，再检查部署账户可访问的系统资源和 SSH 身份认证配置，判断其权限是否可能越过系统管理员边界。本题不依赖 Web 或 User Challenge 的完成记录，也不要求预先拥有主机 Shell。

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
