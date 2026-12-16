---
category: Web Security
summary: "内部运营业务需要使用文件资料，请确认远程导入功能的访问范围。"
level: medium
lab: forge
tags:
  - SSRF
  - FTP
---

Forge Gallery 的远程导入功能与内部管理门户均可处理外部资源。请检查这些功能之间的信任边界，并确认内部文件服务暴露的资料范围。

**访问入口：** `http://<靶机IP>:80/`。直接访问公开画廊，无需 hosts 映射。

~~~quiz
title: 内部运营记录
kind: flag
prompt: |
  提交内部管理门户公告中显示的完整 Flag。
answer: "TTP{aaaaaaaaaaaaaaaa}"
match: trim
hint: 比较客户端直接访问与业务服务代为访问资源时的条件。
~~~

~~~quiz
title: 文件资料记录
kind: flag
prompt: |
  提交内部文件服务中保存的完整 Flag。
answer: "TTP{bbbbbbbbbbbbbbbb}"
match: trim
hint: 检查内部导入功能支持的资源类型，以及它能够读取的文件范围。
~~~
