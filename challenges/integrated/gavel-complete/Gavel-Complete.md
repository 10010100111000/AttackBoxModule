---
summary: 从 PHP Web 入口开始，完整分析原生 Unix Socket 客户端/守护进程与受限 PHP CLI 配置。
level: hard
lab: gavel
---

# Gavel — Complete

## 场景

你已经获得 auctioneer 用户权限。系统中有一个自定义原生工具，它通过 Unix Socket 向 root 守护进程提交 YAML 竞拍项目。守护进程会使用受限的 PHP CLI 环境验证规则。

## 任务

1. 从公开 Git 元数据恢复网站源码，利用 PDO SQL 注入提取 Flag 01。
2. 使用恢复的凭据触发真实 Runkit 规则执行，取得 Flag 02。
3. 使用本地 su 切换到 auctioneer，取得 Flag 03。
4. 逆向分析 `gavel-util` 的请求格式、环境变量收集与 Unix Socket 通信。
5. 分析 `gaveld` 的 peer credential 检查、PHP 子进程调用和 `RULE_PATH` 处理。
6. 利用可读 PHP ini 路径覆盖受限配置，并通过第二次规则提交取得 Root Flag 04。

```quiz
title: Inventory SQL Injection (Flag 01)
kind: flag
prompt: |
  从库存排序参数的 PDO SQL 注入中提取 challenge_secrets 表内 inventory_audit 对应的 Flag。
answer: "TTP{gavelasqli2m4p7x}"
match: trim
hint: |
  关注 sort 被放进反引号标识符后，PDO 如何处理查询模板中的问号。
```

```quiz
title: Runkit PHP Execution (Flag 02)
kind: flag
prompt: |
  使用 Flag 01 阶段恢复的管理员凭据触发真实 Runkit 规则执行，并以 www-data 身份读取 /opt/gavel/flags/web.txt。
answer: "TTP{gavelbweb2m4p7xy}"
match: trim
hint: |
  修改规则本身不会执行代码。需要找到会调用 ruleCheck 的真实竞拍请求。
```

```quiz
title: Local User Access (Flag 03)
kind: flag
prompt: |
  完成前两个 Flag 阶段，通过本地 su 身份切换到 auctioneer，并读取 /home/auctioneer/user.txt。
answer: "TTP{gavelcusr2m4p7xy}"
match: trim
hint: |
  检查 sshd_config 中的 DenyUsers，并区分 SSH 登录与本地 su 身份验证。
```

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
