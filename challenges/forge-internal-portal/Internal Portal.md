---
category: Web Security
summary: "Forge Gallery 提供远程图片导入功能，服务端请求的访问范围需要评估。"
level: medium
lab: forge
tags:
  - SSRF
---

Forge Gallery 支持上传本地图片和从 URL 导入图片。请从公开画廊开始，评估远程导入功能的访问边界，并提交通过本题取得的业务标记。

**访问入口：** `http://<靶机IP>:80/`

~~~quiz
title: 内部公告中的业务标记
kind: flag
prompt: |
  提交内部管理门户公告中显示的完整 Flag。
answer: "TTP{ocja6hewmu3gsp6q}"
match: trim
hint: 检查远程导入请求的最终访问对象，留意响应是否来自预期的公开站点。
~~~
