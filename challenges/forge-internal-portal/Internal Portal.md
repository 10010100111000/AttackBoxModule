---
summary: 通过真实 URL 导入功能绕过目标限制，访问内部管理门户并读取第一枚 Flag。
level: medium
lab: forge
---

# Internal Portal

## 场景

Forge Gallery 提供图片 URL 导入功能。内部管理门户不允许外部客户端直接访问，但网站服务器本身可以访问它。

## 前置条件

在 AttackBox 的 hosts 文件中添加目标主机映射：

~~~text
TARGET_IP forge.test admin.forge.test
~~~

将 TARGET_IP 替换为本次靶机实例的 IP。使用 forge.test 访问公开画廊。admin.forge.test 是内部虚拟主机；仅修改 AttackBox 的 hosts 文件并不会让它从外部直接开放。

## 任务

从公开的 Upload from URL 功能入手，绕过 URL 导入器的目标限制，通过服务器访问内部管理门户，并读取公告页面中的第一枚 Flag。

~~~quiz
title: Internal Portal
kind: flag
prompt: |
  通过 SSRF 访问内部管理门户，提交公告页面中显示的第一枚 Flag。
answer: "TTP{aaaaaaaaaaaaaaaa}"
match: trim
hint: 对比直接访问与服务器代为请求的区别，并检查重定向后的目标是否重新经过校验。
~~~
