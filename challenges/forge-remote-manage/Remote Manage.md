---
summary: "普通用户获准参与远程维护，其操作是否始终保持在授权范围内？"
level: medium
lab: forge
---

请从全新靶机实例开始，独立完成公开画廊、内部管理门户、FTP 文件资料和 SSH 普通用户访问路径，再审查系统维护功能及其实际运行权限，验证普通用户与系统管理员之间的边界。不得依赖其他 Challenge 的会话、Flag 或已取得的主机权限。

**访问入口：** `http://<靶机IP>:80/`。直接访问公开画廊，无需 hosts 映射。

~~~quiz
title: 获取系统管理员的 Flag
kind: flag
prompt: |
  提交系统最高权限阶段对应的完整 Flag。
answer: "TTP{dddddddddddddddd}"
match: trim
hint: 比较维护功能在正常和异常情况下的处理行为。
~~~
