---
category: Linux Privilege Escalation
tags:
  - SSH
  - uWSGI
  - Flask
  - D-Bus
  - Command Injection
summary: 在取得普通系统账户后，继续评估应用运行身份、本地进程通信和特权服务的信任边界，确认低权限应用访问是否可能影响系统完整性。
level: hard
lab: oouch
---

# Oouch Root

Oouch 将成员门户、身份授权服务及本地管理组件部署在同一目标环境中。平台运维团队希望确认，应用服务之间的隔离是否足以阻止普通账户进一步影响本机特权操作。

在完成前两个阶段并取得普通系统账户访问权限后，继续调查本地服务的运行身份、通信接口及其参数处理方式。最终目标是取得目标环境中的最高权限，并读取受保护的系统 Flag。

**访问入口：** FTP（21/tcp）、SSH（22/tcp）、成员门户（5000/tcp）及身份授权服务（8000/tcp）。

请在攻击机的 hosts 文件中配置：

```text
<TARGET_IP> consumer.oouch.trytopwn.test
<TARGET_IP> authorization.oouch.trytopwn.test
```

~~~quiz
title: 获取管理员资料区的 Flag
kind: flag
prompt: |
  完成 Web 阶段的账户安全评估，提交管理员资料区中显示的完整 Flag。
answer: "TTP{2b5d7f901a3c6e8f}"
match: trim
~~~

~~~quiz
title: 获取 SSH 用户目录中的 Flag
kind: flag
prompt: |
  使用授权服务暴露的访问材料取得 qtc 的 SSH 访问权限，提交该用户目录中的完整 Flag。
answer: "TTP{4d6f8a0c2e5b7d91}"
match: trim
~~~

~~~quiz
title: 确认内部 SSH 服务端口
kind: question
prompt: |
  qtc 使用独立身份连接本地 qtc-app 账户时，SSH 服务监听的回环端口是多少？提交数字。
answer: "2222"
match: trim
hint: |
  检查本机监听套接字，并区分公开 SSH 服务与仅绑定回环地址的内部服务。
~~~

~~~quiz
title: 定位 uWSGI Unix Socket
kind: question
prompt: |
  Flask Consumer 的 uWSGI Worker 接收本地请求所使用的 Unix Socket 完整路径是什么？
answer: "/tmp/uwsgi.socket"
match: trim
hint: |
  检查 uWSGI 启动配置和 Unix Socket 文件；不要将其与 Authorization 服务的 Socket 混淆。
~~~

~~~quiz
title: 识别特权 IPC 服务
kind: question
prompt: |
  Oouch 本地特权 D-Bus 服务注册的完整 well-known bus name 是什么？
answer: "htb.oouch.Block"
match: trim
hint: |
  使用 D-Bus 服务枚举信息检查已注册的名称，并区分 bus name、object path 与 interface。
~~~

~~~quiz
title: 获取目标系统最高权限区域的 Flag
kind: flag
prompt: |
  在目标环境中取得最高权限后，提交 /root/root.txt 中的完整 Flag。
answer: "TTP{6f8a0c2e4b7d9f13}"
match: trim
~~~
