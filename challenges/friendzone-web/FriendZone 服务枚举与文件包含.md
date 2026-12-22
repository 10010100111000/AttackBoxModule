---
category: Web Security
tags:
  - DNS
  - SMB
  - LFI
summary: "FriendZone 正在上线测试版门户与后台服务，请排查目标暴露的网络服务与 Web 应用，验证访问控制边界。"
level: easy
lab: friendzone
---

FriendZone 正在部署其门户网站与测试版后台。请对目标环境暴露的 Web 应用与关联网络服务开展安全评估，定位隐藏入口与认证边界风险，取得普通用户权限下的验证标记。

访问入口：`http://<靶机IP>/`。

~~~quiz
title: 凭据文件所在的共享目录
kind: question
prompt: |
  在匿名可访问的网络共享中，包含管理后台测试账号凭据的共享名称是什么？
answer: "general"
match: ignore-case
hint: |
  列举目标开放的文件共享服务，检查匿名可读共享中的文本文件。
~~~

~~~quiz
title: 触发文件包含的参数名
kind: question
prompt: |
  在测试版管理面板的图片展示页面中，用于动态加载本地 PHP 脚本的 GET 查询参数名是什么？
answer: "pagename"
match: trim
hint: |
  结合证书信息与域名区域传输结果定位管理子域，登录后查看页面提示的默认查询参数。
~~~

~~~quiz
title: 普通用户主机记录
kind: flag
prompt: |
  提交普通主机用户家目录下 `user.txt` 中保存的完整 Flag。
answer: "TTP{friendzone_user_e4a1c9b2}"
match: trim
hint: |
  对比不同共享目录的写入权限与 Web 端的文件包含逻辑，将两者结合以获取 Web 服务执行权限。
~~~
