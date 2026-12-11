---
category: Web Security
tags:
  - SSTI
summary: Bike 网站尚未正式上线，访客只能留下邮箱等待通知。请检查这个公开页面的服务端处理是否安全。
level: easy
lab: bike
---

Bike 网站目前仍处于建设阶段。公开页面提供一个邮件通知表单，访客可以留下邮箱，以便在服务上线后收到通知。

请从这个公开入口检查表单背后的服务端处理方式，并取得目标 Flag。

**访问入口：** http://<靶机IP>:80/

~~~quiz
title: 识别模板引擎
kind: question
prompt: |
  提交测试输入后，服务器错误堆栈中显示的模板引擎名称是什么？
answer: "Handlebars"
hint: |
  留意解析错误的调用栈，重点查看模板解析器与编译器所在的模块路径。
match: trim
~~~

~~~quiz
title: 确认未定义的标识符
kind: question
prompt: |
  尝试在动态创建的函数中直接调用 Node.js 模块加载器时，错误信息指出哪个标识符未定义？
answer: "require"
hint: |
  比较 CommonJS 模块包装器提供的局部变量与动态函数所处的执行作用域。
match: trim
~~~

~~~quiz
title: 确认命令执行身份
kind: question
prompt: |
  验证命令执行后，Web 服务进程使用的 Linux 用户身份是什么？
answer: "root"
hint: |
  在继续读取目标资源前，先确认命令执行上下文的身份。
match: trim
~~~

~~~quiz
title: 获取服务端 Flag
kind: flag
prompt: |
  提交从目标服务中取得的完整 Flag。
answer: "TTP{bywwm5ytdnyo7ztr}"
match: trim
~~~
