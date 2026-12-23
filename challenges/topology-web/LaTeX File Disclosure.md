---
category: Web Security
tags:
  - LaTeX Injection
  - File Read
  - Virtual Host Enumeration
summary: 数学系提供的公式渲染服务允许访客提交单行表达式。请检查它如何处理输入，以及生成图片时能够访问哪些文件。
level: easy
lab: topology
---

数学系的在线公式工具最近被纳入例行安全检查。你需要从公开网站找到渲染服务，检查它对输入内容的处理方式，并确认开发站点的访问控制是否可靠。

**初始 hosts 映射：** 将靶机 IP 映射到 `topology.ttp` 和 `latex.topology.ttp`。

**访问入口：** `http://topology.ttp:80/`。

~~~quiz
title: 开发站点验证记录
kind: flag
prompt: |
  找到开发站点并通过其访问控制后，提交验证记录中的完整 Web Flag。
answer: "TTP{w3b7k2m5q6r4t2vd}"
match: trim
hint: |
  观察主页提供的公式工具。注意它接受的是单行数学表达式，而不是完整的 LaTeX 文档。
~~~
