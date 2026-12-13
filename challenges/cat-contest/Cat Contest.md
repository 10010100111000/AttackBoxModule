---
category: Web Security
tags:
  - XSS
  - SQLi
summary: "哪只猫能入围？评委得先看到参赛者提交的照片。"
level: medium
lab: cat
---

# 作品评选

The Best Cat Competition 正在征集猫咪照片。会员提交作品后，评委会从投稿中选出入围选手。

访问入口为 `http://<靶机IP>/`。

~~~quiz
title: 比赛网站的服务器文件
kind: flag
prompt: |
  请提交从比赛网站服务器取得的 `web.txt` 文件中的完整内容。
answer: "TTP{zdoqnd5u67fgsr2q}"
match: trim
hint: |
  从自己提交的作品开始，对照会员页面和评委处理后的结果，留意哪些由会员填写的资料会在后续业务中再次使用。
~~~
