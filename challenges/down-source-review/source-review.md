---
summary: 分析网站检测服务的 URL 处理行为，通过本地文件读取取得独立 Flag。
level: easy
lab: down
---

**访问入口：** http://<靶机IP>:80/。

# Source Review

网络监控网站允许用户提交 URL，服务器通过真实网络工具检查站点状态。请从分配的靶机初始状态开始，自行侦察对外服务并识别公开的 URL 检测应用，了解正常链接检查流程，再检查服务器对不同资源地址的处理方式。题面不预先提供域名、端口清单或服务入口。

~~~quiz
title: File Read Flag
kind: flag
prompt: |
  利用公开的 URL 检测功能读取目标上的 File Read Flag。
answer: "TTP{ucbewcjjwwqxedu3}"
match: trim
hint: 比较正常链接预览与其他输入情况下的业务反馈。
~~~
