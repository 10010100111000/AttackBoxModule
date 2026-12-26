---
category: Linux Fundamentals
level: medium
lab: footprinting
summary: 区分 SSH 主机密钥与用户密钥，关联 SMB/rsync 凭据并验证公钥认证和本地转发边界。
tags:
  - SSH
  - Credential Auditing
  - Port Forwarding
---
# 维护账户与隧道审计

Northstar 的维护主机仍开放 SSH 远程管理。服务器主机密钥用于证明远端服务身份，而维护账户使用独立的用户密钥完成认证。交接资料分散在公共文件共享与旧发布归档中，迁移复核要求确认密钥归属及认证边界。

请检查 SMB 公共共享中的维护资料，并从 rsync 发布归档中识别与用户公钥匹配的私钥。使用该密钥登录维护账户，检查 Home 目录及维护记录的实际权限；随后验证 SSH 本地端口转发的允许目标与拒绝边界。

~~~quiz
title: SSH 协议版本
kind: question
prompt: 服务 Banner 声明使用的 SSH 协议版本是什么？
answer: "2.0"
hint: 读取 SSH 握手 Banner 中 SSH- 后面的协议版本。
match: trim
~~~

~~~quiz
title: Ed25519 主机密钥
kind: question
prompt: 服务器提供的 Ed25519 主机密钥在公钥行中使用什么算法标识？
answer: "ssh-ed25519"
hint: 使用 ssh-keyscan 获取服务端主机密钥，注意公钥行的第二列。
match: trim
~~~

~~~quiz
title: 主机密钥指纹摘要
kind: question
prompt: OpenSSH 默认显示的 SHA 指纹使用哪种摘要算法？
answer: "SHA256"
hint: 使用 ssh-keygen -lf 查看服务端主机密钥指纹。
match: trim
~~~

~~~quiz
title: 维护账户
kind: question
prompt: SMB 交接记录中指定的 SSH 维护账户名称是什么？
answer: "test"
hint: 检查公共共享中的 deployment-note.txt。
match: trim
~~~

~~~quiz
title: 用户密钥算法
kind: question
prompt: 维护账户公布的用户公钥使用什么算法标识？
answer: "ssh-ed25519"
hint: 这是客户端用于证明账户身份的公钥，不是服务器 Host Key。
match: trim
~~~

~~~quiz
title: 匹配的私钥文件
kind: question
prompt: rsync 候选归档中，与 SMB 公布的用户公钥匹配的私钥文件名是什么？不含扩展名。
answer: "maintenance_ed25519"
hint: 使用 ssh-keygen -y 从每个候选私钥派生公钥，再比较密钥主体或指纹。
match: trim
~~~

~~~quiz
title: 服务器认证方式
kind: question
prompt: SSH 服务器为维护账户公布的认证方式是什么？
answer: "publickey"
hint: 使用错误认证方式触发一次失败响应，检查服务器返回的可继续认证方式。
match: trim
~~~

~~~quiz
title: 本地转发目标
kind: question
prompt: 维护账户被允许通过 SSH 本地端口转发访问的目标地址是什么？
answer: "127.0.0.1:3306"
hint: 比较直接访问数据库端口与建立 SSH -L 转发后的连接结果。
match: trim
~~~

~~~quiz
title: 维护记录文件权限
kind: question
prompt: 登录后查看 connection-notes.txt，其八进制权限模式是什么？
answer: "440"
hint: 使用 stat 检查文件权限；不要只根据能否读取来推断是否可写。
match: trim
~~~

~~~quiz
title: Home 目录写入边界
kind: question
prompt: 登录维护账户后，当前 Home 目录是否允许该账户创建文件？
answer: "no"
hint: 同时检查目录权限与文件权限。
match: trim
~~~

~~~quiz
title: SSH 维护记录
kind: flag
prompt: 提交你通过 SSH 维护账户访问取得的完整标记值。
answer: "TTP{footprinting_ssh_5e21a8}"
hint: 使用匹配的用户私钥完成公钥认证，再读取维护记录。
match: trim
~~~
