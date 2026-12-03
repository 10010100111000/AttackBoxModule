---
summary: 一家游戏门户网站提供公开的游戏资讯和会员服务，另有一个供内部人员使用的管理站点。检查应用的认证流程与账户功能，找到通往目标文件的路径。
level: intermediate
lab: goodgames
---

# 场景

一家游戏门户网站提供公开的游戏资讯和会员服务。管理站点使用独立的虚拟主机提供服务，公开页面不会直接展示其地址。

请从公开页面开始，检查应用的请求、响应和账户行为，逐步了解不同站点之间的关系。

## 目标准备

将目标 IP 映射到本机 hosts 文件中的 `goodgames.trytopwn.test`，例如：

```text
<TARGET_IP> goodgames.trytopwn.test
```

不要预先添加内部管理子域名；通过 HTTP Host 枚举发现独立的管理虚拟主机。

# 任务

完成对该应用的安全评估，取得 Web 服务账户权限范围内的 Flag。

```quiz
title: 获取 Web Flag
kind: flag
prompt: |
  从公开游戏门户开始调查，沿着应用提供的账户与管理功能寻找可利用的安全缺陷，最终读取 Web 服务账户目录中的 Flag。
answer: "TTP{aaaaaaaaaaaaaaaa}"
match: trim
```
