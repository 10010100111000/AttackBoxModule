---
summary: 从图片上传功能开始，调查服务端 URL 获取、内部文件服务与本地权限边界。
level: medium
lab: forge
---

# Forge

## 场景

Forge 是一个社区图片画廊。用户可以上传本地图片，也可以让网站从 URL 导入图片。内部管理门户和文件服务并不直接对外开放。

请从公开网站和正常图片导入功能开始，逐步调查服务器能够访问哪些内部资源。

## 任务

1. 利用图片导入链取得 user 账户的 User Flag。
2. 通过 SSH 登录后，继续审计 root 授权的远程管理脚本，取得 Root Flag。

~~~quiz
title: User Flag
kind: flag
prompt: |
  从公开图片导入功能开始，利用内部管理门户及文件服务取得 user 账户的 User Flag。
answer: "TTP{aaaaaaaaaaaaaaaa}"
match: trim
hint: 关注 URL 校验发生在请求之前还是之后，以及内部管理门户提供了什么额外能力。
~~~

~~~quiz
title: Root Flag
kind: flag
prompt: |
  取得 SSH 立足点后，检查 sudo 授权的 Python 管理程序，利用其异常处理行为取得 Root Flag。
answer: "TTP{bbbbbbbbbbbbbbbb}"
match: trim
hint: 阅读完整的异常处理逻辑，尤其注意调试器启动时继承了什么权限和交互终端。
~~~
