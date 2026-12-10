---
summary: 通过 Marketing 网站的 PHP 文件包含漏洞绕过路径过滤，读取 SSH 私钥并取得 michael 用户立足点。
level: medium
lab: trick
---

# 场景

你已经从 Payroll 的配置文件中发现了 Marketing 网站。现在需要检查该站点的页面加载方式，确认用户输入是否影响服务端文件访问。

# 任务

访问 Marketing 站点前，确认你已按前一题的说明，将实际发现的 Marketing 主机名映射到靶机 IP 的 `/etc/hosts`；不要提前猜测子域名。\n\n调查页面参数与服务端文件加载行为，绕过路径过滤，利用真实 PHP-FPM 进程的文件访问权限读取 michael 的 SSH 私钥。使用该密钥登录 SSH，读取用户目录中的 Flag。

```quiz
title: Marketing Access
kind: flag
prompt: 通过 Marketing 网站的文件包含漏洞取得 SSH 立足点，并提交 michael 用户的 Flag。
answer: "TTP{x4onlgicwazpqipo}"
match: trim
hint: 不要只检查过滤规则本身；还要理解字符串替换的执行顺序，以及 PHP-FPM 工作进程的身份。
```
