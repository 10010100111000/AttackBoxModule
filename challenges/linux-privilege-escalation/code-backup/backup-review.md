---
summary: 从既有 Linux 用户权限检查备份服务与路径校验，取得 Root Flag。
level: easy
lab: code
---

# Backup Review

## 前置条件

你已在 Code 靶机中获得本地用户访问权限。请调查该用户可执行的管理程序，结合本机真实文件与配置完成安全评估。

~~~quiz
title: Root Flag
kind: flag
prompt: |
  获取 /root/root.txt 中的 Flag。
answer: "TTP{c7ow6nftgyqsxhmw}"
match: trim
hint: 检查程序在接收路径后，何时校验、何时实际访问目标。
~~~
