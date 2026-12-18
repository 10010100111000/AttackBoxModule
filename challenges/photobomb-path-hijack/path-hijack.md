---
category: Linux Privilege Escalation
tags:
  - Command Injection
  - Sudo
  - PATH Hijacking
summary: 照片服务账户拥有一项免密维护操作。检查脚本调用外部程序时是否信任了可被低权限用户影响的环境。
level: easy
lab: photobomb
---

# 维护脚本权限审查

Photobomb 的维护脚本负责整理原始图片文件。请从平台提供的目标开始，调查应用运行账户的权限，并检查该账户可使用的维护操作，最终取得 root 权限。

~~~quiz
title: 照片打印服务用户的 Flag
kind: flag
prompt: |
  取得照片打印应用运行用户的执行权限后，提交该账户对应的完整 User Flag。
answer: "TTP{izpcsw254hd7jyco}"
match: trim
hint: |
  检查公开服务的认证信息和打印功能，观察 filetype 参数如何进入服务端命令。取得应用运行账户权限后，再调查该账户获准执行的维护操作。
~~~

~~~quiz
title: Root Flag
kind: flag
prompt: |
  利用免密维护脚本中的环境信任问题取得 root 权限，提交完整 Root Flag。
answer: "TTP{eyulrmsymzel4f2j}"
match: trim
hint: |
  取得应用运行账户权限后，检查 sudo -l，阅读授权脚本及其 Bash 配置，重点关注 PATH、SETENV 和未使用绝对路径的外部命令。
~~~
