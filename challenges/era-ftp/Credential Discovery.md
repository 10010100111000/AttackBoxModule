---
summary: 设计工作室希望核对资料协作、账户使用与主机维护之间的权限边界。
level: medium
lab: era
---

# Credential Discovery

设计工作室使用网站和文件平台处理日常资料，并维护文件传输与主机运维服务。本练习要求核对这些业务与账户的权限范围。

## 实验访问

**访问入口：** http://<靶机IP>:80/。请从公开工作室网站开始，沿着正常页面导航找到文件协作入口；如果实际页面或 HTTP 响应揭示了需要域名访问的业务服务，再将发现的域名映射到靶机 IP。

## 提交范围

- 提交文件传输服务部署资料中的完整 FTP Flag。

本题从靶机初始状态开始独立完成，不要求先取得其他 Challenge 的 Flag 或账户访问。

~~~quiz
title: Credential Discovery Flag
kind: flag
prompt: |
  提交文件传输服务部署资料中的完整 FTP Flag。
answer: "TTP{37ccqul6fhuaste7}"
match: trim
hint: 比较不同业务服务的账户使用范围。
~~~
