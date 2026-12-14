---
summary: "内部运营业务需要使用文件资料，请确认其访问范围是否受到适当限制。"
level: medium
lab: forge
---

请从全新靶机实例开始，独立访问公开画廊并检查远程图片导入功能。完成内部管理门户的发现与访问后，再审查其文件导入业务能够接触的 FTP 资料范围，提交文件资料阶段的 Flag。不得依赖其他 Challenge 的会话或已取得的 Flag。

**访问入口：** `http://<靶机IP>:80/`。直接访问公开画廊，无需 hosts 映射。

~~~quiz
title: 获取内部文件资料中的 Flag
kind: flag
prompt: |
  提交内部文件资料中保存的完整 Flag。
answer: "TTP{bbbbbbbbbbbbbbbb}"
match: trim
hint: 比较不同业务功能能够接触的资料范围。
~~~
