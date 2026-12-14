---
summary: "内部运营业务需要使用文件资料，请确认其访问范围是否受到适当限制。"
level: medium
lab: forge
---

Forge Gallery 提供图片上传和远程导入功能。请从靶机初始状态开始，自行侦察公开业务与对外服务，通过正常图片导入流程发现内部管理门户，再调查内部文件资料的访问边界，取得文件资料阶段的 Flag。**访问入口：** `http://<靶机IP>:80/`。题面不预先提供内部门户地址、域名或已建立的管理会话。

~~~quiz
title: 获取内部文件资料中的 Flag
kind: flag
prompt: |
  提交内部文件资料中保存的完整 Flag。
answer: "TTP{bbbbbbbbbbbbbbbb}"
match: trim
hint: 比较不同业务功能能够接触的资料范围。
~~~
