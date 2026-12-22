---
category: Linux Fundamentals
level: easy
lab: footprinting
summary: 检查一项遗留 Finger 服务，枚举公开用户目录并读取指定账户的公开资料。
tags:
  - Finger
  - User Enumeration
  - Information Disclosure
---
# 公开用户目录

Northstar 曾使用 Finger 为运维人员提供远程用户目录查询。服务迁移后，这个入口仍然对外开放，公开目录和用户资料是否包含不应披露的信息尚未复核。

请识别 Finger 服务，先枚举服务公开的用户列表，再查询相关账户的详细资料，确认其中是否包含额外的运维信息。

~~~quiz
title: Finger 用户资料标记
kind: flag
prompt: 提交你从 Finger 用户资料响应中取得的完整标记值。
answer: "TTP{footprinting_finger_3d91a7}"
hint: Finger 支持查询远端用户列表和单个用户资料；不要只停留在端口识别。
match: trim
~~~
