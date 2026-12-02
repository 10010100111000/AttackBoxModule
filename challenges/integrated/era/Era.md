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

以下五枚 Flag 都在同一台靶机内，**无需按顺序获取，也不要求先完成其他 Challenge**。每个提交框只接受对应来源的 Flag；如果在探索中发现另一阶段的 Flag，请提交到相应的题目，不要将它填进当前答案框。

| 提交框 | 要找的准确位置 | 判定内容 |
| --- | --- | --- |
| Archive Access | 文件平台其他账户备份包 `site-backup-30-08-24.zip` 内 `ops/archive-audit.txt` | 文档里的 Archive Flag |
| Identity Recovery | 管理员登录 `http://file.era.test/manage.php` 后，`Administration audit` 区域 | `Review token`（Identity Flag） |
| Credential Discovery | FTP（TCP 21）`/deployment/transfer-audit.txt` | `Reference`（FTP Flag） |
| Local Access | Linux 普通用户 `eric` 的 `/home/eric/user.txt` | 文件里的 User Flag |
| Signature Audit | Linux root 的 `/root/root.txt` | 文件里的 Root Flag |

文件名、服务、账户及目标位置仅用于说明提交范围，不代表必须采用唯一攻击方法。

~~~quiz
title: Archive Access Flag
kind: flag
prompt: |
  从其他账户获取备份包 `site-backup-30-08-24.zip`，提交其中 `ops/archive-audit.txt` 内的 Archive Flag。其他文件中的 Flag 不计入此题。
answer: "TTP{4rht22etlbor44mu}"
match: trim
hint: 比较自己的文件 ID 与管理页面展示的下载链接；文件记录的所有者是否在读取时验证？
~~~

~~~quiz
title: Identity Recovery Flag
kind: flag
prompt: |
  取得文件平台管理员会话，提交 `http://file.era.test/manage.php` 页面 `Administration audit` 区域的 `Review token`，即 Identity Flag。
answer: "TTP{v474xfgkr6kn7sou}"
match: trim
hint: 安全问题更新时，后端使用的是当前登录账户还是请求中传入的用户名？
~~~

~~~quiz
title: Credential Discovery Flag
kind: flag
prompt: |
  访问目标的真实 FTP 服务（TCP 21），读取 `/deployment/transfer-audit.txt` 并提交 `Reference` 字段中的 FTP Flag。
answer: "TTP{37ccqul6fhuaste7}"
match: trim
hint: 留意数据库内 bcrypt 摘要与系统服务登录之间的关系；FTP 并不允许每个 Web 账户登录。
~~~

~~~quiz
title: Local Access Flag
kind: flag
prompt: |
  借助内部 SSH2 服务获得普通用户 `eric` 的访问权限，提交 `/home/eric/user.txt` 中的 User Flag。
answer: "TTP{4t5ieypauufs2rbt}"
match: trim
hint: 检查源码里 format 参数和 fopen 的拼接方式。某些 PHP 扩展会注册额外的流包装器。
~~~

~~~quiz
title: Signature Audit Flag
kind: flag
prompt: |
  研究 ELF 签名与周期监控程序的信任缺陷，获得 root 权限，提交 `/root/root.txt` 中的 Root Flag。
answer: "TTP{q7ffyssqih7xosbr}"
match: trim
hint: 签名存在与签名有效不是同一件事；关注检查是否对实际可执行内容进行密码学验证。
~~~
