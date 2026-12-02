---
category: Linux Privilege Escalation
tags:
  - Python
summary: "这家在线编程平台的老板坚信：只要界面够黑，程序就够安全。你有两次机会让他重新考虑这句话。"
level: easy
lab: code
---

# Code

## 一封未署名的邀请

Code 最近推出了在线 Python 编辑器。网站允许访客运行程序，注册用户还能保管自己的代码作品。运营团队把这台主机叫作“永不翻车号”，甚至在公告板上写着：**绝对安全，谢绝质疑。**

现在，一封未署名的审计邀请落到了你手里。你拥有本实验目标的授权访问权，能接触的就是它公开提供的网站与网络服务。

## 交付物

管理员声称自己留了两份不会被外人拿到的证明。你不必替他保守这个秘密——只需要把两份 Flag 交回来。

~~~quiz
title: 获取 /home/app-production/user.txt
kind: flag
prompt: |
  提交目标机器中 /home/app-production/user.txt 的完整 Flag。
answer: "TTP{gsscvayhx3r4fhmk}"
match: trim
~~~

~~~quiz
title: 获取 /root/root.txt
kind: flag
prompt: |
  提交目标机器中 /root/root.txt 的完整 Flag。
answer: "TTP{c7ow6nftgyqsxhmw}"
match: trim
~~~
