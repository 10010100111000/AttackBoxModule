---
category: Web Security
tags:
  - SSTI
summary: 成绩计算工具会把课程类别和权重组合成结果页面，请检查用户输入在服务端的处理方式。
level: easy
lab: perfection
---

# 成绩计算审查

Perfection Learning Services 提供成绩加权计算工具，供学生整理不同课程项目的成绩与占比。请检查成绩计算流程是否始终将用户输入作为普通数据处理，并完成本题的 Web 安全目标。

**访问入口：** `http://<靶机IP>/`

~~~quiz
title: 取得计算服务账户的 Flag
kind: flag
prompt: |
  利用成绩计算功能中的模板处理缺陷，读取应用运行账户可访问的完整 Flag。
answer: "TTP{p4n6d2f7k3m5qvta}"
match: trim
hint: |
  先正常提交一组成绩，观察类别名称和权重如何进入计算结果。检查服务端是否把用户提供的类别内容当作普通数据，还是再次交给模板引擎解析。
~~~
