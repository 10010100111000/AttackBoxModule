---
summary: 设计工作室希望核对资料协作、账户使用与主机维护之间的权限边界。
level: medium
lab: era
---

# Local Access

设计工作室使用网站和文件平台处理日常资料，并维护文件传输与主机运维服务。本练习要求核对这些业务与账户的权限范围。

## 实验访问

**访问入口：** `http://<靶机IP>:80/`。先从公开网站开始；页面会链接到独立的文件平台。识别文件平台主机名后，再将其映射到同一靶机 IP。

## 提交范围

- 提交主机普通系统用户持有的完整 User Flag。

每个提交框对应独立的业务区域或账户身份，请按实际取得的标记归属提交。

~~~quiz
title: Local Access Flag
kind: flag
prompt: |
  提交主机普通系统用户持有的完整 User Flag。
answer: "TTP{4t5ieypauufs2rbt}"
match: trim
hint: 关注 FTP 暴露的 PHP 配置与 SSH2 扩展，再回到文件预览功能检查它如何处理流协议。
~~~
