---
category: Web Security
tags:
  - SQLi
summary: 一家在线商店把购物车交给独立结算服务处理，商品信息却并不完全由浏览器提供。
level: medium
lab: shared
---

Shared Market 提供商品浏览、购物车和测试结算功能。请从公开商店开始，了解购物车数据如何在结算过程中被处理，并检查服务端是否正确区分业务数据与客户端输入。

**初始访问入口：** `https://shared.trytopwn.test/`。先将 `shared.trytopwn.test` 映射到靶机 IP。购物车结算按钮会进入独立的结算站点；从正常结算流程发现 `checkout.shared.trytopwn.test` 后，再将该主机名映射到同一目标 IP。不要预先添加尚未发现的主机名。

~~~quiz
title: 获取结算系统的 Flag
kind: flag
prompt: |
  检查商店的正常结算流程，提交从结算数据中取得的完整 Web Flag。
hint: |
  捕获正常结算请求，检查 custom_cart Cookie 中的商品编码如何传递给结算服务，再观察服务端如何使用该值查询商品记录。
answer: "TTP{xn2ydwrsgbycvbcf}"
match: trim
~~~
