---

category: Web Security
tags:
  - SQLi
summary: 监控服务器承载多项业务，请辨认真实管理应用并检查其系统权限。
level: hard
lab: pebbles
---

**访问入口：** `http://<靶机IP>:3305/zm/`。这是 ZoneMinder 管理应用的直接入口，无需先进行端口扫描。

一台视频监控服务器承载 ZoneMinder 监控管理应用。维护人员希望确认其管理功能是否严格遵守系统权限边界。请直接从上方给出的 ZoneMinder Web 入口开始，检查真实管理功能与数据库访问之间的权限边界，并完成从 Web 执行上下文到主机最高权限的完整验证。题面不预先提供其他服务端口或内部服务清单。

~~~quiz
title: 识别监控管理应用
kind: question
prompt: |
  目标主机实际运行的监控管理应用叫什么？
answer: "ZoneMinder"
match: trim
hint: |
  先识别实际运行的监控管理应用，再从其正常管理界面确认产品名称。不要把摄像头设备型号当作管理软件名称。
~~~

~~~quiz
title: 确认监控应用版本
kind: question
prompt: |
  当前监控管理应用运行的版本号是多少？
answer: "1.29.0"
match: trim
hint: |
  在 ZoneMinder 控制台页面中查找产品版本信息；不要用主机操作系统版本代替应用版本。
~~~

~~~quiz
title: 定位日志查询字段
kind: question
prompt: |
  在监控应用的日志查询请求中，哪个 POST 字段控制返回记录的数量？
answer: "limit"
match: trim
hint: |
  在浏览器开发者工具的 Network 面板中查看加载日志时的 POST 表单数据，关注与结果条数有关的字段。
~~~

~~~quiz
title: 确认 Web 命令执行身份
kind: question
prompt: |
  通过 Web 服务执行系统命令时，命令实际以哪个 Linux 用户身份运行？
answer: "www-data"
match: trim
hint: |
  使用只显示当前身份的无害命令确认；不要把文件写入者或数据库账户误当作 PHP 命令执行身份。
~~~

~~~quiz
title: 查明 MySQL 的 UDF 插件目录变量
kind: question
prompt: |
  MySQL 用哪个系统变量返回 UDF 插件目录？
answer: "@@plugin_dir"
match: trim
hint: |
  UDF 是由数据库服务器加载的共享库。检查 MySQL 服务器变量中与插件目录有关的设置。
~~~

~~~quiz
title: 确认 MySQL 服务进程身份
kind: question
prompt: |
  当前靶机的 MySQL 服务进程以哪个 Linux 用户运行？
answer: "root"
match: trim
hint: |
  这里问的是 mysqld 进程的操作系统用户，不是 ZoneMinder 连接数据库时使用的 zmuser。
~~~

~~~quiz
title: 监控主机最终权限
kind: flag
prompt: |
  提交从监控主机最高权限下取得的完整 Flag。
answer: "TTP{6iecahkppv6yo7pd}"
match: trim
hint: |
  当 Web 命令执行身份无法读取最终目标时，继续分析数据库服务进程本身的操作系统权限，以及它能够加载和执行什么扩展。
~~~
