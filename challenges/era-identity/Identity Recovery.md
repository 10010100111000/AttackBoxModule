---
summary: 设计工作室希望核对资料协作、账户使用与主机维护之间的权限边界。
level: medium
lab: era
---

# Identity Recovery

设计工作室使用网站和文件平台处理日常资料，并维护文件传输与主机运维服务。本练习要求核对这些业务与账户的权限范围。

## 实验访问

**访问入口：** `http://<靶机IP>:80/`。先从公开网站开始；页面会链接到独立的文件平台。识别文件平台主机名后，再将其映射到同一靶机 IP。

## 提交范围

- 提交文件平台归档材料中的完整 Archive Flag。
- 提交文件平台管理员业务区域中的完整 Identity Flag。

每个提交框对应独立的业务区域或账户身份，请按实际取得的标记归属提交。

~~~quiz
title: Archive Access Flag
kind: flag
prompt: |
  提交文件平台归档材料中的完整 Archive Flag。
answer: "TTP{4rht22etlbor44mu}"
match: trim
hint: 登录后观察文件列表和下载请求中的对象标识；比较账户实际拥有的文件与接口允许下载的文件。
~~~

~~~quiz
title: Identity Recovery Flag
kind: flag
prompt: |
  提交文件平台管理员业务区域中的完整 Identity Flag。
answer: "TTP{v474xfgkr6kn7sou}"
match: trim
hint: 检查安全问题更新功能是否验证被修改账户的归属，再观察恢复登录后可访问的管理区域。
~~~
