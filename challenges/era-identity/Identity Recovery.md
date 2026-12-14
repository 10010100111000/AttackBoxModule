---
summary: 设计工作室希望核对资料协作、账户使用与主机维护之间的权限边界。
level: medium
lab: era
---

# Identity Recovery

设计工作室使用网站和文件平台处理日常资料，并维护文件传输与主机运维服务。本练习要求核对这些业务与账户的权限范围。

## 实验访问

**访问入口：** `http://<靶机IP>:80/`。请从公开工作室网站开始，沿着正常页面导航找到文件协作入口；如发现需要域名访问的业务服务，再自行将发现的域名映射到靶机 IP。

## 提交范围

- 提交文件平台管理员业务区域中的完整 Identity Flag。

每个提交框对应独立的业务区域或账户身份，请按实际取得的标记归属提交。

~~~quiz
title: Identity Recovery Flag
kind: flag
prompt: |
  提交文件平台管理员业务区域中的完整 Identity Flag。
answer: "TTP{v474xfgkr6kn7sou}"
match: trim
hint: 观察账户维护操作与身份之间的关联。
~~~
