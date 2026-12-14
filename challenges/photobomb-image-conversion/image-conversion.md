---
summary: "打印业务接收多种图片处理选项，请确认这些选项的作用范围。"
level: medium
lab: photobomb
---

Photobomb 用户可以选择图片、格式和尺寸，并下载处理结果。请熟悉一次正常照片处理，核对这些业务选项是否影响了应用服务的权限。

**访问入口：** `http://<靶机IP>:80/`。

提交照片打印应用运行用户对应的 Flag。

~~~quiz
title: 获取应用运行用户的 Flag
kind: flag
prompt: |
  提交照片打印应用运行用户对应的完整 Flag。
answer: "TTP{izpcsw254hd7jyco}"
match: trim
hint: 比较不同正常选项的处理结果。
~~~
