---
category: Linux Privilege Escalation
tags:
  - Cron
summary: "谁在后台维护持续运行的监控任务？"
level: medium
lab: health
---

# 监控服务维护

Health Monitoring Tool 定期检查指定网址。运维人员可以配置 Webhook，让检查结果直接送到团队使用的系统里。

访问入口为 `http://health.test/`。请在本机 `hosts` 文件中将该域名映射到靶机 IP。

~~~quiz
title: 内部应用
kind: flag
prompt: |
  提交与内部应用对应的完整 Flag。
answer: "TTP{j6jijotrg24frqx2}"
match: trim
~~~

~~~quiz
title: 普通用户
kind: flag
prompt: |
  提交普通 Linux 用户对应的完整 Flag。
answer: "TTP{pp6pe5nie54g4cpa}"
match: trim
~~~

~~~quiz
title: 最终提交 · 系统管理员
kind: flag
prompt: |
  提交管理员对应的完整 Flag。
answer: "TTP{lzcdqyhcck2pynnu}"
match: trim
~~~
