---
category: Web Security
summary: "Forge Gallery 提供远程图片导入功能。请检查这项业务能否访问原本不对外开放的内部资源。"
level: medium
lab: forge
tags:
  - SSRF
---

Forge Gallery 支持上传本地图片和从 URL 导入图片。请从公开画廊开始，检查远程导入功能的访问边界，并确认内部管理门户中是否存在不应由外部用户获取的信息。

**访问入口：** `http://<靶机IP>:80/`。直接访问公开画廊，无需 hosts 映射。

~~~quiz
title: 内部公告中的业务标记
kind: flag
prompt: |
  提交内部管理门户公告中显示的完整 Flag。
answer: "TTP{eeeeeeeeeeeeeeee}"
match: trim
hint: 比较公开导入功能与服务器代为请求资源时的访问范围。
~~~
