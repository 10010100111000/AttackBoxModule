---
summary: 利用管理员文件预览与 PHP 扩展的真实流包装器，获得本地普通用户身份。
level: medium
lab: era
---

# Local Access

## 实验访问

使用实验环境分配的目标 IP，在攻击盒子 `/etc/hosts` 中添加 `<目标IP> era.test file.era.test`。访问 Web 入口 `http://era.test/` 和文件平台 `http://file.era.test/`；FTP 位于同一目标的 TCP 21 端口。这是仅供实验使用的域名，不需要查询公网 DNS。

## 场景

管理员可以通过文件预览功能查看已上传的文件。服务器还启用了用于内部连接的 PHP SSH2 扩展。

## 任务

分析文件预览与内部 SSH2 服务，最终以 Linux 普通用户 `eric` 的身份读取 `/home/eric/user.txt`，提交该文件中的 **User Flag**。管理员页面中的审计令牌不是本题答案。

**判题范围：** 只提交上述指定位置的 Flag。它与同一靶机中的其他 Flag 分开判定，阶段之间不要求连续完成。

~~~quiz
title: Local Access Flag
kind: flag
prompt: |
  分析文件预览与内部 SSH2 服务，最终以 Linux 普通用户 `eric` 的身份读取 `/home/eric/user.txt`，提交该文件中的 **User Flag**。管理员页面中的审计令牌不是本题答案。
answer: "TTP{4t5ieypauufs2rbt}"
match: trim
hint: 检查源码里 format 参数和 fopen 的拼接方式。某些 PHP 扩展会注册额外的流包装器。
~~~
