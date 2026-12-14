---
category: Web Security
tags:
  - SQLi
summary: 一家在线商店把购物车交给独立结算服务处理，商品信息却并不完全由浏览器提供。
level: medium
lab: shared
---

Shared Market 提供商品浏览、购物车和测试结算功能。请从公开商店开始，了解购物车数据如何在结算过程中被处理，并检查服务端是否正确区分业务数据与客户端输入。

**访问入口：** http://<TARGET_IP>:80/。如果请求重定向到 HTTPS，请检查响应与 TLS 证书信息，并从实际页面或浏览器请求中识别所需主机名，再自行配置本地解析。

~~~quiz
title: 获取结算系统的 Flag
kind: flag
prompt: |
  检查商店的正常结算流程，提交从结算数据中取得的完整 Web Flag。
answer: "TTP{xn2ydwrsgbycvbcf}"
match: trim
~~~
