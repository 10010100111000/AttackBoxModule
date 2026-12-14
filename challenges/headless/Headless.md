---
summary: "支持门户和内部运维功能处理着不同来源的信息，请检查其跨身份业务边界。"
level: medium
lab: htb-headless
---

# Headless

Headless 的公开网站仍在建设中，支持团队已开放联系表单。请从靶机初始状态开始，自行侦察对外服务并识别公开业务入口，核对客服和运维人员处理资料时的权限边界。题面不预先提供域名、端口清单或服务入口。

本题包含主机普通用户和系统管理员两个目标。请独立完成从公开业务到主机最高权限的完整路径；无需先完成其他专项 Challenge。

~~~quiz
title: 获取主机普通用户的 Flag
kind: flag
prompt: |
  提交主机普通用户阶段对应的完整 Flag。
answer: "TTP{aaaaaaaaaaaaaaaa}"
match: trim
hint: 观察支持请求如何被处理，以及哪些身份会接触相关资料。
~~~

~~~quiz
title: 获取系统管理员的 Flag
kind: flag
prompt: |
  提交系统最高权限阶段对应的完整 Flag。
answer: "TTP{bbbbbbbbbbbbbbbb}"
match: trim
hint: 比较系统维护工作的授权范围与实际运行环境。
~~~
