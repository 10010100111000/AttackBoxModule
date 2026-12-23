---
category: Linux Fundamentals
level: easy
lab: footprinting
summary: 审计遗留 Telnet 服务的协议协商、明文认证、账户访问与文件权限边界。
tags:
  - Telnet
  - Credential Auditing
  - Remote Access
---
# 遗留远程登录入口

Northstar 的一台旧式维护主机仍然开放 Telnet。运维团队希望确认该服务实际提供的协议能力、账户认证策略，以及登录后的资料访问范围。

从外部识别 Telnet 服务，观察连接建立时的协议协商，并使用有限的常见密码候选审计维护账户。登录成功后，检查会话中传输的认证信息、维护资料和目录权限。不要对无关服务进行大规模尝试。

~~~quiz
title: Telnet 服务识别
kind: question
prompt: Nmap 将 TCP 23 端口识别为什么服务？
answer: "telnet"
hint: 使用服务版本识别，而不只查看端口是否开放。
match: trim
~~~

~~~quiz
title: Telnet IAC 控制字节
kind: question
prompt: Telnet 命令解释符 IAC 的十六进制字节值是什么？
answer: "ff"
hint: 用 Netcat 接收初始协商数据，再以十六进制形式检查。
match: trim
~~~

~~~quiz
title: 错误凭据响应
kind: question
prompt: 使用错误密码登录时，系统返回的认证失败提示是什么？
answer: "Login incorrect"
hint: 区分 Telnet 协议协商与 Linux 登录程序返回的认证结果。
match: trim
~~~

~~~quiz
title: 明文认证口令
kind: question
prompt: 在 Telnet 会话抓包中，维护账户 pi 的登录口令是什么？
answer: "1234567"
hint: Telnet 不会加密会话内容。检查 TCP 23 会话的载荷，而不是只看终端回显。
match: trim
~~~

~~~quiz
title: 维护记录权限
kind: question
prompt: 登录后查看 telnet-note.txt，其八进制权限模式是什么？
answer: "440"
hint: 使用 stat 检查文件权限；能够读取不代表能够修改。
match: trim
~~~

~~~quiz
title: Home 目录权限
kind: question
prompt: 维护账户 Home 目录的八进制权限模式是什么？
answer: "750"
hint: 检查当前目录的权限位，并确认登录账户不能在其中创建文件。
match: trim
~~~

~~~quiz
title: Telnet 维护标记
kind: flag
prompt: 提交你通过 Telnet 会话读取的完整标记值。
answer: "TTP{footprinting_telnet_4f82b9}"
hint: 先识别服务并观察认证协商，再进行有限的凭据审计；登录后读取维护记录。
match: trim
~~~
