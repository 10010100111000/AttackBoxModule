---
summary: 从文件访问控制、管理员身份恢复、FTP 服务延伸至 Linux 账户及 ELF 签名信任边界的综合练习。
level: medium
lab: era
---

# Era

## 背景

一间设计工作室同时维护对外网站、内部文件平台、FTP 以及定期执行的系统监控程序。你的起点只有目标主机地址。

需要将主机 IP 映射到 `era.test` 与 `file.era.test`，域名仅供本地实验使用，不是真实互联网域名。

## 目标

以下五枚 Flag 都在同一台靶机内，不强制顺序解锁。独立 Challenge 也可以复用同一靶机与相同答案。

~~~quiz
title: Archive Access Flag
kind: flag
prompt: |
  调查文件下载流程和文件归属校验。从其他用户的文件中恢复站点备份，找到备份中的 Archive Flag。
answer: "TTP{4rht22etlbor44mu}"
match: trim
hint: 比较自己的文件 ID 与管理页面展示的下载链接；文件记录的所有者是否在读取时验证？
~~~

~~~quiz
title: Identity Recovery Flag
kind: flag
prompt: |
  检查账户恢复与安全问题修改之间的信任关系，取得管理员会话，并提交管理页面显示的 Identity Flag。
answer: "TTP{v474xfgkr6kn7sou}"
match: trim
hint: 安全问题更新时，后端使用的是当前登录账户还是请求中传入的用户名？
~~~

~~~quiz
title: Credential Discovery Flag
kind: flag
prompt: |
  分析公开备份中的账户信息，通过真实 FTP 服务找到迁移审计文件并提交 FTP Flag。
answer: "TTP{37ccqul6fhuaste7}"
match: trim
hint: 留意数据库内 bcrypt 摘要与系统服务登录之间的关系；FTP 并不允许每个 Web 账户登录。
~~~

~~~quiz
title: Local Access Flag
kind: flag
prompt: |
  分析预览组件如何构建文件资源地址，借助内部 SSH 服务以普通用户身份读取 User Flag。
answer: "TTP{4t5ieypauufs2rbt}"
match: trim
hint: 检查源码里 format 参数和 fopen 的拼接方式。某些 PHP 扩展会注册额外的流包装器。
~~~

~~~quiz
title: Signature Audit Flag
kind: flag
prompt: |
  调查 monitor 文件的属组权限、签名区段和周期执行逻辑，证明签名身份检查与可执行内容之间的信任缺陷，取得 Root Flag。
answer: "TTP{q7ffyssqih7xosbr}"
match: trim
hint: 签名存在与签名有效不是同一件事；关注检查是否对实际可执行内容进行密码学验证。
~~~
