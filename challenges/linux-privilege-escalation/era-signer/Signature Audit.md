---
summary: 审计系统周期性 ELF 签名检查的信任实现，并获得独立的 Root Flag。
level: hard
lab: era
---

# Signature Audit

## 实验访问

使用实验环境分配的目标 IP，在攻击盒子 `/etc/hosts` 中添加 `<目标IP> era.test file.era.test`。访问 Web 入口 `http://era.test/` 和文件平台 `http://file.era.test/`；FTP 位于同一目标的 TCP 21 端口。这是仅供实验使用的域名，不需要查询公网 DNS。

## 场景

你已经获得 Linux 普通用户访问权限。系统中的一个监控进程会定期处理带签名区段的 ELF 可执行文件。

## 任务

在取得 Linux 普通用户访问权限后，研究周期执行的 `monitor`、ELF 签名与属组权限，最终读取 `/root/root.txt` 并提交其中的 **Root Flag**。`status.log` 中的监控日志不是 Flag。

**判题范围：** 只提交上述指定位置的 Flag。它与同一靶机中的其他 Flag 分开判定，阶段之间不要求连续完成。

~~~quiz
title: Signature Audit Flag
kind: flag
prompt: |
  在取得 Linux 普通用户访问权限后，研究周期执行的 `monitor`、ELF 签名与属组权限，最终读取 `/root/root.txt` 并提交其中的 **Root Flag**。`status.log` 中的监控日志不是 Flag。
answer: "TTP{q7ffyssqih7xosbr}"
match: trim
hint: 签名存在与签名有效不是同一件事；关注检查是否对实际可执行内容进行密码学验证。
~~~
