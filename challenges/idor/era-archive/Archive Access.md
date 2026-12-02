---
summary: 审计文件下载中的 IDOR，查找其他账户的 ZIP 备份并提取审计 Flag。
level: easy
lab: era
---

# Archive Access

## 实验访问

使用实验环境分配的目标 IP，在攻击盒子 `/etc/hosts` 中添加 `<目标IP> era.test file.era.test`。访问 Web 入口 `http://era.test/` 和文件平台 `http://file.era.test/`；FTP 位于同一目标的 TCP 21 端口。这是仅供实验使用的域名，不需要查询公网 DNS。

## 场景

ERA 为设计团队提供文件托管服务。你可以创建自己的账户并上传文件，平台会为每个文件分配数字编号。

## 任务

调查文件下载时的账户归属检查，获取其他账户的备份包 `site-backup-30-08-24.zip`，并提交压缩包内 `ops/archive-audit.txt` 中的 **Archive Flag**。其他文件里的 Flag 不属于本题。

**判题范围：** 只提交上述指定位置的 Flag。它与同一靶机中的其他 Flag 分开判定，阶段之间不要求连续完成。

~~~quiz
title: Archive Access Flag
kind: flag
prompt: |
  调查文件下载时的账户归属检查，获取其他账户的备份包 `site-backup-30-08-24.zip`，并提交压缩包内 `ops/archive-audit.txt` 中的 **Archive Flag**。其他文件里的 Flag 不属于本题。
answer: "TTP{4rht22etlbor44mu}"
match: trim
hint: 比较自己的文件 ID 与管理页面展示的下载链接；文件记录的所有者是否在读取时验证？
~~~
