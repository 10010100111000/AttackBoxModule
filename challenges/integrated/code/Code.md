---
summary: 从 Python 在线编辑器出发，获得 Linux 立足点并调查备份任务的权限边界。
level: easy
lab: code
---

# Code

## 场景

目标是一台提供 Python 在线编辑服务的 Linux 主机。平台可以运行示例、保存代码并管理个人代码片段。请从正常网站使用和公开服务侦察开始，分析该环境的信任边界。

## 目标

在一个靶机中提交两个独立 Flag，无需手动解锁。**不要将其他平台的域名用于本题。**

~~~quiz
title: User
kind: flag
prompt: |
  获取 Python 服务所属 Linux 账户主目录内的 user.txt。
answer: "TTP{gsscvayhx3r4fhmk}"
match: trim
hint: 关注服务端 Python 执行环境与限制规则的实际边界。
~~~

~~~quiz
title: Root
kind: flag
prompt: |
  审查系统中的本地账户、维护任务与文件路径处理，获得 /root/root.txt。
answer: "TTP{c7ow6nftgyqsxhmw}"
match: trim
hint: 检查用户可执行的日常维护程序及其输入数据。
~~~
