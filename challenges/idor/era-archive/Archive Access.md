---
summary: 审计文件下载中的 IDOR，查找其他账户的 ZIP 备份并提取审计 Flag。
level: easy
lab: era
---

# Archive Access

## 场景

ERA 为设计团队提供文件托管服务。你可以创建自己的账户并上传文件，平台会为每个文件分配数字编号。

## 任务

调查文件下载流程和文件归属校验。从其他用户的文件中恢复站点备份，找到备份中的 Archive Flag。

~~~quiz
title: Archive Access Flag
kind: flag
prompt: |
  调查文件下载流程和文件归属校验。从其他用户的文件中恢复站点备份，找到备份中的 Archive Flag。
answer: "TTP{4rht22etlbor44mu}"
match: trim
hint: 比较自己的文件 ID 与管理页面展示的下载链接；文件记录的所有者是否在读取时验证？
~~~
