---
category: Web Security
tags:
  - SQLi
  - Password Cracking
summary: 一套旧版网络配置管理平台仍对外开放，后台保存着多份历史配置记录。检查它的查询与认证边界，找出不应公开的数据。
level: medium
lab: quackerjack
---

网络运维团队在迁移前留下了一套配置管理后台。当前入口仍可访问，部分历史记录可能不该继续对外开放。检查这套应用的查询与认证边界，找出并提交归档记录中的验证标记。

管理入口使用 HTTPS 8081 端口。

~~~quiz
title: 管理平台版本
kind: question
prompt: |
  登录页面页脚显示的 rConfig 版本号是什么？
answer: "3.9.4"
match: trim
hint: |
  查看登录页面底部的版本信息。
~~~

~~~quiz
title: 归档配置记录
kind: flag
prompt: |
  提交从历史网络配置记录中取得的完整 Flag。
answer: "TTP{quackerjack_snippet_exposure_5c1a8d}"
match: trim
hint: |
  关注命令管理页面的查询逻辑，以及数据库中保存的历史配置内容。
~~~
