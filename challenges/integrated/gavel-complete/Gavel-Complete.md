---
summary: 从 PHP Web 入口开始，完整分析原生 Unix Socket 客户端/守护进程与受限 PHP CLI 配置。
level: hard
lab: gavel
---

# Gavel — Complete

## 场景

你已经获得 auctioneer 用户权限。系统中有一个自定义原生工具，它通过 Unix Socket 向 root 守护进程提交 YAML 竞拍项目。守护进程会使用受限的 PHP CLI 环境验证规则。

## 任务

1. 重复完成 SQL 注入、Runkit Web 执行和 auctioneer 本地用户阶段。
2. 逆向分析 `gavel-util` 的请求格式、环境变量收集与 Unix Socket 通信。
3. 分析 `gaveld` 的 peer credential 检查、PHP 子进程调用和 `RULE_PATH` 处理。
4. 利用可读 PHP ini 路径覆盖受限配置，并通过第二次规则提交取得 Root。
5. 读取 `/root/root.txt`。

```quiz
title: Root Privilege Escalation (Flag 04)
kind: flag
prompt: |
  完成前三个 Flag 阶段，利用 gaveld 的 RULE_PATH 配置选择缺陷取得 UID 0，并读取 /root/root.txt。
answer: "TTP{gaveldroot2m4p7x}"
match: trim
hint: |
  gavel-util 会把环境变量收集到 JSON env 对象。查看 gaveld 在选择 PHP CLI 配置文件时是否信任客户端提供的路径。
```
