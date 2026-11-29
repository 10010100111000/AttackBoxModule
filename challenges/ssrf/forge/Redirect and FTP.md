---
summary: 调查 URL 导入器的目标限制、HTTP 重定向行为，以及内部 FTP 文件读取能力。
level: medium
lab: forge
---

# Redirect and FTP

## 场景

图片画廊支持从 URL 导入图片。内部还有一个仅允许本机访问的管理门户。请从公开导入功能入手，弄清楚 URL 校验、重定向和内部管理功能之间的关系。

## 前置条件

在 AttackBox 的 hosts 文件中添加目标主机映射：

~~~text
TARGET_IP forge.test admin.forge.test
~~~

将 TARGET_IP 替换为本次靶机实例的 IP。之后使用 forge.test 访问画廊。admin.forge.test 是内部虚拟主机，不应直接从 AttackBox 访问成功。

## 任务

通过 SSRF 访问内部管理站点，读取公告中披露的文件服务信息，并利用管理端 URL 导入功能读取 FTP 中的文件，提交 User Flag。

~~~quiz
title: Internal File Read
kind: flag
prompt: |
  绕过 URL 导入器的目标限制，访问内部管理门户，并利用其 FTP 导入能力读取 User Flag。
answer: "TTP{aaaaaaaaaaaaaaaa}"
match: trim
hint: 检查 URL 黑名单是否区分大小写，并留意 HTTP 客户端是否自动跟随重定向。
~~~
