---
category: Linux Privilege Escalation
tags:
  - SQLi
  - XXE
  - FTP
  - SSH
  - Password Cracking
  - Credential Reuse
summary: MetaPress 的预约平台承载着日常活动安排。请独立评估这台主机，并确认业务账户与系统权限之间的安全边界。
level: easy
lab: metatwo
---

# MetaTwo

MetaPress 通过线上平台管理活动预约。请从给定目标开始完成一次独立安全评估，最终取得主机的最高权限。

~~~quiz
title: 预约服务查询参数
kind: question
prompt: |
  BookingPress 服务查询请求中，哪个参数存在 SQL 注入问题？
answer: "total_service"
match: trim
hint: |
  对比正常服务查询请求中的参数与响应，留意由客户端提交、参与服务查询的字段。
~~~

~~~quiz
title: WordPress 密码哈希格式
kind: question
prompt: |
  SQLi 提取的 manager 密码哈希采用哪种格式？
answer: "PHPass"
match: trim
hint: |
  观察哈希前缀，并结合 WordPress 5.6.2 的密码存储实现判断。
~~~

~~~quiz
title: 受限内容管理账户
kind: question
prompt: |
  恢复凭据后，能够访问 WordPress 媒体库的受限账户名称是什么？
answer: "manager"
match: trim
hint: |
  检查 SQL 查询返回的用户记录，区分具有管理权限的账户与日常内容管理账户。
~~~

~~~quiz
title: 音频文件中的 XML 元数据块
kind: question
prompt: |
  WordPress 媒体库解析漏洞处理的 XML 元数据块名称是什么？
answer: "iXML"
match: trim
hint: |
  检查 WAV 文件的 RIFF 元数据结构，留意其中承载 XML 内容的块。
~~~

~~~quiz
title: 配置中的 FTP 主机
kind: question
prompt: |
  从 WordPress 配置中恢复的 FTP 主机名是什么？
answer: "ftp.metapress.htb"
match: trim
hint: |
  检查配置文件中的 FTP 连接设置，区分主机名、账户名和密码。
~~~

~~~quiz
title: 邮件脚本中的 SMTP 用户名
kind: question
prompt: |
  FTP 邮件脚本配置的 SMTP 用户名是什么？
answer: "jnelson@metapress.htb"
match: trim
hint: |
  检查邮件脚本中的 SMTP 身份配置，注意用户名的完整格式。
~~~

~~~quiz
title: SSH 登录对应的本地账户
kind: question
prompt: |
  使用邮件脚本中恢复的凭据登录 SSH 后，对应的本地账户名称是什么？
answer: "jnelson"
match: trim
hint: |
  登录后确认当前会话的实际账户身份，不要直接把邮件地址当作系统用户名。
~~~

~~~quiz
title: Passpie 私钥口令
kind: question
prompt: |
  恢复 Passpie 加密私钥所需的主口令是什么？
answer: "blink182"
match: trim
hint: |
  检查用户主目录中的 Passpie 密钥材料，针对加密私钥进行离线口令审计。
~~~

~~~quiz
title: 获取 jnelson 的用户级 Flag
kind: flag
prompt: |
  提交从 jnelson 用户上下文中取得的完整 Flag。
answer: "TTP{m2twp7x4k6q3n5vd}"
match: trim
hint: |
  确认 SSH 会话的实际身份，并检查该账户能够读取的用户级目标。
~~~

~~~quiz
title: 获取系统 Root Flag
kind: flag
prompt: |
  提交取得系统最高权限后读取的完整 Flag。
answer: "TTP{r7k4m2v7q5x3n6pd}"
match: trim
hint: |
  Passpie 中保存的是加密凭据；主口令与其中 root@ssh 条目的账户密码并不是同一个值。
~~~
