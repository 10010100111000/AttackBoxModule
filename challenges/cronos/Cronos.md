---
summary: 从网络服务侦察出发，完成真实 DNS、Web 安全和 Linux 定时任务的综合渗透测试。
level: medium
lab: cronos
---

# Cronos

## 场景

一台 Linux 服务器运行着对外网络服务与业务站点。请从目标 IP 和开放端口开始，调查其对外资产、应用程序与系统权限。

使用 DNS 获得的域名需要解析到实验目标 IP；如果你的环境没有自动 DNS 解析，请自行配置临时 DNS 或在 hosts 文件中添加发现的主机名。请勿直接使用其他平台的 `.htb` 域名。

## 考察目标

综合 Lab 有四个可独立提交的 Flag。不要求按提交顺序解锁；同一靶机也用于四道专项 Challenge。

~~~quiz
title: DNS Discovery
kind: flag
prompt: |
  使用目标提供的真实 DNS 服务完成信息收集，提交 DNS Discovery Flag。
answer: "TTP{cctbjjzdoohnkagq}"
match: trim
hint: 识别目标的权威 DNS 区域，并检查服务器是否允许未授权客户端传送完整区域数据。
~~~

~~~quiz
title: Web Authentication
kind: flag
prompt: |
  调查发现的 Web 应用的身份验证边界，获取业务系统内的 Web Authentication Flag。
answer: "TTP{nkgjrsn2mk2rq72z}"
match: trim
hint: 观察登录流程的真实数据库行为。
~~~

~~~quiz
title: Web Execution
kind: flag
prompt: |
  在目标服务账户权限下完成进一步验证，获取 User Flag。
answer: "TTP{qadsvj5r3akpj4yq}"
match: trim
hint: 分析已登录页面的正常网络诊断请求。
~~~

~~~quiz
title: Root
kind: flag
prompt: |
  检查本机任务与文件权限，获得容器内 root 权限并提交 Root Flag。
answer: "TTP{qqjt5bi3jefgdrnm}"
match: trim
hint: 从低权限账户开始查看定时执行的程序及文件所有者。
~~~
