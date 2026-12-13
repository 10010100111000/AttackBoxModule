---
category: Web Security
tags:
  - XSS
  - SQLi
summary: The Best Cat Competition 通过网站接受参赛资料，并由评委审核作品。
level: medium
lab: cat
---

The Best Cat Competition 正在接受新的猫咪参赛作品。请注册普通账户、提交参赛资料，并检查网站如何处理用户内容与评审流程。

本题仅考察公开网站的 Web 安全目标，完成后提交 Web Flag。

**访问地址：** http://cat.trytopwn.test/

首次访问前，将靶机 IP 与 `cat.trytopwn.test` 添加到本机 hosts 文件。

~~~quiz
title: 猫咪比赛网站的 Web Flag
kind: flag
prompt: |
  请提交 Cat 网站阶段取得的完整 Web Flag。
answer: "TTP{zdoqnd5u67fgsr2q}"
match: trim
hint: |
  从普通账户提交参赛资料开始，观察资料在公开页面与评审流程中的呈现差异。
~~~
