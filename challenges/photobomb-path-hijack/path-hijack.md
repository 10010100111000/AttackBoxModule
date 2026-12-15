---
category: Linux Privilege Escalation
tags:
  - Sudo
  - PATH Hijacking
summary: 照片服务账户拥有一项免密维护操作。检查脚本调用外部程序时是否信任了可被低权限用户影响的环境。
level: easy
lab: photobomb
---

# Maintenance Path

Photobomb 的维护脚本负责整理原始图片文件。请从全新靶机的公开服务开始，独立取得照片打印应用账户的执行权限，再审查该账户可使用的维护操作。

**访问入口：** http://<靶机IP>:80/

本题不依赖 Image Conversion Challenge 的完成记录或预先取得的 wizard 会话。请从公开首页重新调查技术支持凭据、打印页面和图片转换流程；取得 wizard 权限后，再检查免密维护脚本。最终只提交 Root Flag。

~~~quiz
title: 获取系统 Root Flag
kind: flag
prompt: |
  利用免密维护脚本中的环境信任问题取得 root 权限，提交完整 Root Flag。
answer: "TTP{eyulrmsymzel4f2j}"
match: trim
hint: |
  从公开页面的 JavaScript 找到打印页面访问方式，使用正常打印流程确认服务端行为，再调查 filetype 参数是否进入 shell 命令。取得 wizard 权限后运行 sudo -l，阅读授权脚本及其 Bash 配置，重点关注 PATH、SETENV 和未使用绝对路径的外部命令。
~~~
