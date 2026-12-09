---
summary: 利用内部管理端的第二层 URL 导入功能，通过真实 FTP 协议读取文件并取得第二枚 Flag。
level: medium
lab: forge
---

# FTP File Read

## 前置条件

先完成 Internal Portal，取得内部公告中的第一枚 Flag，并记录公告披露的 FTP 连接信息。

## 场景

内部管理门户提供了独立的 URL 导入功能。与公开画廊不同，该功能支持 FTP 等协议。FTP 服务只监听目标本机地址。

## 任务

利用管理端的 URL 导入功能读取 FTP 目录中的 ftp.txt，提交其中的第二枚 Flag。

~~~quiz
title: FTP File Read
kind: flag
prompt: |
  通过内部管理端的 URL 导入功能读取 FTP 文件 ftp.txt，提交文件中的 Flag。
answer: "TTP{bbbbbbbbbbbbbbbb}"
match: trim
hint: 注意公开导入器与内部导入器允许的协议并不相同。
~~~
