---
summary: "照片打印服务同时承担图片处理与日常维护，请核对这两项职责的权限。"
level: medium
lab: photobomb
---

Photobomb 为客户提供在线照片打印服务。用户可以选择图片、设置尺寸并下载处理后的文件。请先了解正常打印流程，再审查应用账户和维护工作之间的权限边界。

本题包含应用运行用户和系统管理员两个目标。

~~~quiz
title: 获取应用运行用户的 Flag
kind: flag
prompt: |
  提交照片打印应用运行用户对应的完整 Flag。
answer: "TTP{izpcsw254hd7jyco}"
match: trim
hint: 比较正常图片处理的输入与结果。
~~~

~~~quiz
title: 获取系统管理员的 Flag
kind: flag
prompt: |
  提交系统最高权限阶段对应的完整 Flag。
answer: "TTP{eyulrmsymzel4f2j}"
match: trim
hint: 比较维护操作的授权范围与实际运行环境。
~~~
