---
summary: 使用 FTP 中发现的 SSH 私钥建立真实 SSH 会话，并读取 user 账户的立足点 Flag。
level: medium
lab: forge
---

# SSH Foothold

## 前置条件

先完成 FTP File Read，确认 FTP 目录结构并找到用于 SSH 登录的私钥备份。

## 场景

FTP 服务公开了用户目录中的一份 SSH 私钥备份。目标 SSH 服务允许对应公钥登录 user 账户。

## 任务

使用取得的私钥通过 SSH 登录 user，读取 /home/user/user.txt 并提交第三枚 Flag。

~~~quiz
title: SSH Foothold
kind: flag
prompt: |
  使用 FTP 中取得的 SSH 私钥登录 user，并提交 /home/user/user.txt 中的 Flag。
answer: "TTP{cccccccccccccccc}"
match: trim
hint: 确认私钥格式、文件权限和 SSH 登录用户。
~~~
