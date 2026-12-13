---
summary: "新作者准备把书稿和封面一起送到编辑手里。"
level: medium
lab: editorial
---

# 新书投稿

Editorial Tiempo Arriba 接受新作者投稿。作者可以填写书籍资料、预览封面，再把稿件交给编辑。

~~~quiz
title: 主机普通用户
kind: flag
prompt: |
  提交主机上普通用户账户的完整 Flag。
answer: "TTP{editorial_user_default}"
match: trim
hint: 留意封面预览请求由哪一端发起，以及内部服务是否只对本机开放。
~~~

~~~quiz
title: 最终提交 · Linux root 账户
kind: flag
prompt: |
  提交 Linux 主机上 `root` 账户的完整 Flag。
answer: "TTP{editorial_root_default}"
match: trim
hint: 当前部署文件不一定保留所有历史信息；同时检查生产账户允许执行的管理操作。
~~~
