---
summary: 分析网站检测服务的 URL 处理行为，通过本地文件读取取得独立 Flag。
level: easy
lab: down
---

# Source Review

## 场景

**访问入口：** `http://<靶机IP>:80/`。

网络监控网站允许用户提交 URL，服务器通过真实网络工具检查站点状态。

## 任务

**访问入口：** `http://<靶机IP>:80/`。

判断工具能否访问服务器本地资源，通过文件读取找到对应的 File Read Flag。

~~~quiz
title: File Read Flag
kind: flag
prompt: |
  利用公开的 URL 检测功能读取目标上的 File Read Flag。
answer: "TTP{ucbewcjjwwqxedu3}"
match: trim
hint: 比较正常链接预览与其他输入情况下的业务反馈。
~~~
