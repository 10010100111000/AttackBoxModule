---
summary: "从接收投稿到维护图库，Forge 如何管理图片？"
level: medium
lab: forge
---

# 图库运营

Forge 是一个社区图库。投稿时，你可以从电脑选择一张照片，也可以直接填入图片的网址。

~~~quiz
title: 内部图库
kind: flag
prompt: |
  提交内部管理门户页面中的完整 Flag。
answer: "TTP{aaaaaaaaaaaaaaaa}"
match: trim
hint: 比较公开业务与内部资源的访问范围。
~~~

~~~quiz
title: 内部文件
kind: flag
prompt: |
  提交内部文件正文中的完整 Flag。
answer: "TTP{bbbbbbbbbbbbbbbb}"
match: trim
hint: 留意运营业务的资料来源与可见范围。
~~~

~~~quiz
title: 主机普通用户
kind: flag
prompt: |
  提交主机上普通用户账户的完整 Flag。
answer: "TTP{cccccccccccccccc}"
match: trim
hint: 区分业务资料访问与主机账户访问。
~~~

~~~quiz
title: 最终提交 · Linux root 账户
kind: flag
prompt: |
  提交 Linux 主机上 `root` 账户的完整 Flag。
answer: "TTP{dddddddddddddddd}"
match: trim
hint: 检查维护功能在正常和异常情况下的权限边界。
~~~
