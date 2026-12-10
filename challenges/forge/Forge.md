---
summary: 从公开图片画廊开始，逐层调查 SSRF、内部 FTP、SSH 立足点与本地权限边界。
level: medium
lab: forge
---

# Forge

## 场景

Forge 是一个社区图片画廊。用户可以上传本地图片，也可以让网站从 URL 导入图片。内部管理门户和文件服务并不直接对外开放。

请从公开网站开始调查，逐步完成内部资源访问、文件读取、SSH 登录和本地权限审计。

## 任务

依次取得四个阶段的 Flag：

1. 通过 SSRF 访问内部管理门户，取得第一枚 Flag。
2. 利用管理端 URL 导入功能读取 FTP 文件，取得第二枚 Flag。
3. 使用 FTP 中发现的 SSH 私钥登录 user，取得第三枚 Flag。
4. 审计 sudo 授权的 Python 管理程序，取得 Root Flag。

~~~quiz
title: Internal Portal
kind: flag
prompt: |
  通过公开图片导入功能访问内部管理门户，读取公告页面中的第一枚 Flag。
answer: "TTP{aaaaaaaaaaaaaaaa}"
match: trim
hint: 先检查 URL 导入器的目标限制，以及 HTTP 客户端如何处理重定向。
~~~

~~~quiz
title: FTP File Read
kind: flag
prompt: |
  利用内部管理门户提供的 URL 导入能力，通过 FTP 读取指定文件并取得第二枚 Flag。
answer: "TTP{bbbbbbbbbbbbbbbb}"
match: trim
hint: 公告中包含文件服务的连接信息；留意内部导入器支持的协议。
~~~

~~~quiz
title: SSH Foothold
kind: flag
prompt: |
  从 FTP 文件服务中找到 SSH 私钥，登录目标的 user 账户并读取立足点 Flag。
answer: "TTP{cccccccccccccccc}"
match: trim
hint: 区分 FTP 可访问的目录与用户登录后的主目录。
~~~

~~~quiz
title: Root
kind: flag
prompt: |
  取得 user 的 SSH shell 后，利用 sudo 授权的 Python 远程管理程序取得 Root Flag。
answer: "TTP{dddddddddddddddd}"
match: trim
hint: 检查程序的异常处理路径，以及调试器继承的有效权限。
~~~
