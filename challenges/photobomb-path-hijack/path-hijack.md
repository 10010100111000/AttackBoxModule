---
summary: 从靶机初始状态开始检查图片处理服务与系统维护脚本之间的权限边界。
level: easy
lab: photobomb
---

# Maintenance Path

Photobomb 为客户提供在线照片打印服务。请从分配的靶机初始状态开始，自行侦察公开服务并调查正常图片处理流程，通过真实的文件转换路径取得应用服务账户的执行能力。系统管理员为该账户配置了一项免密维护操作，用于整理原始图片文件。

请检查维护脚本如何定位并调用系统程序，以及当前账户是否能够影响该过程。题面不预先提供域名、端口清单、SSH 服务信息或已有 Shell。

~~~quiz
title: Maintenance Path
kind: flag
prompt: |
  审计当前账户可执行的免密维护脚本，取得 root 权限并提交 Root Flag。
answer: "TTP{eyulrmsymzel4f2j}"
match: trim
hint: 比较日常维护操作的授权范围与实际执行环境。
~~~
