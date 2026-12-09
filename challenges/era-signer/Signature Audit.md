---
summary: 设计工作室希望核对资料协作、账户使用与主机维护之间的权限边界。
level: hard
lab: era
---

# Signature Audit

设计工作室使用网站和文件平台处理日常资料，并维护文件传输与主机运维服务。本练习要求核对这些业务与账户的权限范围。

## 实验访问

将平台分配的目标 IP 映射到本地实验域名 `era.test` 和 `file.era.test`。公开网站入口为 `http://era.test/`。

## 提交范围

- 提交主机系统管理员持有的完整 Root Flag。

每个提交框对应独立的业务区域或账户身份，请按实际取得的标记归属提交。

本练习需要先取得普通系统用户访问权限，可接续同一 Lab 的其他题目。

~~~quiz
title: Signature Audit Flag
kind: flag
prompt: |
  提交主机系统管理员持有的完整 Root Flag。
answer: "TTP{q7ffyssqih7xosbr}"
match: trim
hint: 比较维护功能的检查结果与其信任的内容。
~~~
