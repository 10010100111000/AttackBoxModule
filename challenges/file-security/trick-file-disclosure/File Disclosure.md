---
summary: 利用 Payroll SQL 注入中的数据库文件读取能力，发现隐藏的 Marketing 虚拟主机并读取受限文件。
level: medium
lab: trick
---

# 场景

你已经发现 Payroll 服务并确认其登录流程存在 SQL 注入。继续分析数据库账户的权限边界，判断它是否只能访问数据库记录。

# 任务

调查 MariaDB 的文件读取能力，利用真实的 `LOAD_FILE()` 读取数据库服务账户有权限访问的文件，取得其中的 File Disclosure 标记。

读取 Nginx 虚拟主机配置时，会发现 Marketing 虚拟主机以及单独的 Payroll audit 文件路径。利用 `LOAD_FILE()` 读取该文件中的 File Disclosure Flag。配置注释提供了 audit 文件的相对线索。\n\n同一配置还会暴露一个尚未加入 hosts 文件的站点。请根据实际发现的主机名，将它映射到靶机 IP 后再访问，不要预先添加未知域名。

例如，发现 Marketing 主机名后，在 AttackBox 执行：

```sh
echo '<TARGET_IP> <DISCOVERED_HOSTNAME>' | sudo tee -a /etc/hosts
```

其中两个占位符分别替换为平台提供的靶机 IP，以及你从配置文件中实际发现的主机名。

```quiz
title: File Disclosure
kind: flag
prompt: 利用 SQL 注入触发 MariaDB LOAD_FILE()，读取数据库服务账户可访问的文件并提交其中的标记。
answer: "TTP{rkauwb2tx4wdmj6p}"
match: trim
hint: 数据库账户的 FILE 权限与 MariaDB 进程的 Linux 文件权限共同决定了可以读取什么。
```
