---
category: Linux Privilege Escalation
tags:
  - Sudo
  - SSH
summary: "Timing 运维团队希望确认受限特权下载工具的配置是否会影响主机最高权限边界。"
level: medium
lab: timing
---

Timing 服务器已纳入本次安全评估。请从给定目标独立开展调查，验证特权命令行工具与主机最高权限的安全边界。

~~~quiz
title: 图片加载接口参数名
kind: question
prompt: |
  `image.php` 用于接收目标文件路径的 GET 参数名是什么？
answer: "img"
match: ignore-case
~~~

~~~quiz
title: 数据库配置源码记录
kind: flag
prompt: |
  提交 `db_conn.php` 源码注释中保存的完整 Flag。
answer: "TTP{timing_lfi_source_6n2k8p4m}"
match: trim
hint: |
  检查 `image.php` 对参数路径的过滤方式，尝试通过 PHP 过滤器封装读取应用源码。
~~~

~~~quiz
title: 时序识别出的普通账号
kind: question
prompt: |
  利用登录接口的响应时间差异，可枚举出哪个有效普通用户名？
answer: "aaron"
match: ignore-case
~~~

~~~quiz
title: 资料更新越权字段
kind: question
prompt: |
  提交资料更新请求时，可额外附带并修改账户权限等级的字段名是什么？
answer: "role"
match: ignore-case
~~~

~~~quiz
title: Web 服务私有记录
kind: flag
prompt: |
  提交 Web 服务身份私有目录中保存的完整 Flag。
answer: "TTP{timing_www_data_3m8x5v2q}"
match: trim
hint: |
  先利用登录响应时间差异识别有效普通账户并登录，再检查资料更新请求的可写字段以进入后台上传页面。结合上传文件名的生成规则与本地文件包含路径，读取 Web 服务身份私有目录中的记录。
~~~

~~~quiz
title: 普通用户主机记录
kind: flag
prompt: |
  提交普通主机用户家目录下 `user.txt` 中保存的完整 Flag。
answer: "TTP{timing_user_7k4p9w2n5c8r}"
match: trim
hint: |
  获得 Web 执行能力后检查 `/opt` 下的源码备份压缩包，解包并查看其中的版本库提交历史，留意历史配置中残留的密码与本地系统用户的复用情况。
~~~

~~~quiz
title: Root 权限记录
kind: flag
prompt: |
  提交 Root 权限目录下 `root.txt` 中保存的完整 Flag。
answer: "TTP{timing_root_2h9v4d6s1m8x}"
match: trim
hint: |
  检查当前用户的 `sudo` 授权命令及其底层调用的下载工具特性，验证下载输出文件在当前目录或配置覆盖下的写入权限边界。
~~~
