---
category: Web Security
tags:
  - Authentication Bypass
  - CrushFTP
  - User Management
summary: 调查文件传输服务的 HTTP 认证边界，理解身份验证状态与管理员用户管理功能之间的关系。
level: intermediate
lab: soulmate
---

# CrushFTP Admin Access

## 场景

Soulmate 的主站之外还运行着一个文件传输管理门户。它使用独立的虚拟主机，并提供用户、组和 Virtual File System（VFS）管理功能。

请先枚举虚拟主机，再检查管理门户实际运行的 CrushFTP 版本和 HTTP 身份验证流程。

## 任务

利用目标版本中的真实认证绕过问题取得 CrushFTP 管理访问。在 User Manager 中为当前管理员账户创建一个只读 VFS 映射（例如将 /admin-checkpoint 映射到服务器本地的 /opt/crushftp/flags），通过 Files 页面下载 admin.txt 并提交 Admin Flag。

~~~quiz
title: CrushFTP Admin Flag
kind: flag
prompt: |
  通过 CrushFTP 管理访问建立只读 VFS 映射，浏览并下载 admin.txt，提交其中的 Admin Flag。
answer: "TTP{hxafczydee5rsvgd}"
match: trim
hint: 关注 HTTP Authorization 头、会话 Cookie 与管理员用户创建流程。
~~~
