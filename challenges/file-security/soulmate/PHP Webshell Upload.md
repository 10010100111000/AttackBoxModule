---
category: Web Security
tags:
  - File Upload
  - Virtual File System
  - PHP
summary: 审计 CrushFTP 管理员对用户 VFS 的配置能力，理解文件服务目录与 Web 文档根目录之间的边界。
level: intermediate
lab: soulmate
---

# PHP Webshell Upload

## 场景

CrushFTP 为不同用户提供独立的 Virtual File System。主站 PHP 应用的 Web 文档根目录与文件传输服务运行在同一台主机上。

检查 Ben 用户的 VFS 映射和目录权限，确认文件服务允许访问哪些本地目录。

## 任务

通过真实的 CrushFTP 文件管理能力将 PHP 文件写入 Web 文档根目录，并证明它由 PHP-FPM 执行。读取 Web Flag。

\`\`\`quiz
title: Web Flag
kind: flag
prompt: |
  通过 CrushFTP 的 VFS 文件写入路径取得 Web 服务账户的代码执行能力，读取 Web Flag。
answer: "TTP{yrx2zzy32um3ibat}"
match: trim
hint: 分清虚拟路径与服务器上的真实文件系统路径；上传成功后还要确认 PHP 解释器是否处理该文件。
\`\`\`
