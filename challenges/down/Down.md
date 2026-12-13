---
summary: "一次可用性检查背后，谁在照看这套监控服务？"
level: medium
lab: down
---

# 网站可用性监控

网站打不开时，Down 可以帮你从另一处检查。输入网址，页面会显示服务是否可用。

~~~quiz
title: 链接预览中的文件
kind: flag
prompt: |
  提交链接预览所显示的文件正文中的完整 Flag。
answer: "TTP{ucbewcjjwwqxedu3}"
match: trim
hint: |
  区分预览页面的标题和被预览文件的正文。
~~~

~~~quiz
title: 诊断服务账户
kind: flag
prompt: |
  提交诊断服务账户持有的完整 Flag。
answer: "TTP{fcrpzxqpqgvqpu33}"
match: trim
hint: 比较页面上提供的不同功能及其实际处理结果。
~~~

~~~quiz
title: 主机普通用户
kind: flag
prompt: |
  提交主机上普通用户账户的完整 Flag。
answer: "TTP{6fkqvye4g46znicf}"
match: trim
~~~

~~~quiz
title: 最终提交 · Linux root 账户
kind: flag
prompt: |
  提交 Linux 主机上 `root` 账户的完整 Flag。
answer: "TTP{kf6rorl2vavezogv}"
match: trim
~~~
