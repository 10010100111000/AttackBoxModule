---
summary: "社区图片画廊与内部运营服务共享同一台主机，请检查它们的访问边界。"
level: medium
lab: forge
---

Forge 是一个社区图片画廊，支持本地上传和远程图片导入。请从公开站点的正常操作开始，审查社区业务与内部运营资源之间的权限边界。

请从全新靶机实例开始，依次完成内部管理门户、内部文件资料、主机普通用户和系统管理员四个阶段。四个 Flag 都应通过当前实例的实际业务路径取得，不依赖其他 Challenge 的会话或完成记录。

**访问入口：** `http://<靶机IP>:80/`。直接访问公开画廊，无需 hosts 映射。

~~~quiz
title: 获取内部管理门户的 Flag
kind: flag
prompt: |
  提交内部管理门户中保存的完整 Flag。
answer: "TTP{aaaaaaaaaaaaaaaa}"
match: trim
hint: 比较公开业务与内部资源的访问范围。
~~~

~~~quiz
title: 获取内部文件资料中的 Flag
kind: flag
prompt: |
  提交内部文件资料中保存的完整 Flag。
answer: "TTP{bbbbbbbbbbbbbbbb}"
match: trim
hint: 留意运营业务的资料来源与可见范围。
~~~

~~~quiz
title: 获取主机普通用户的 Flag
kind: flag
prompt: |
  提交主机普通用户阶段对应的完整 Flag。
answer: "TTP{cccccccccccccccc}"
match: trim
hint: 区分业务资料访问与主机账户访问。
~~~

~~~quiz
title: 获取系统管理员的 Flag
kind: flag
prompt: |
  提交系统最高权限阶段对应的完整 Flag。
answer: "TTP{dddddddddddddddd}"
match: trim
hint: 检查维护功能在正常和异常情况下的权限边界。
~~~
