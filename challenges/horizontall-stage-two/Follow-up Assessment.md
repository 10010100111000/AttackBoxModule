---
category: Linux
tags:
  - Linux
summary: 在保留现有环境状态的前提下，继续完成 Horizontall 的安全评估。
level: easy
lab: horizontall
---

# Further Assessment

初步评估已经完成。请继续检查同一目标环境，验证尚未解决的安全问题，并完成后续评估任务。

目标实例会保留上一阶段的运行状态，无需重新部署。

提交本阶段要求的全部 Flag。

~~~quiz
title: 阶段验证 A
kind: flag
prompt: |
  提交本阶段要求的 Flag。
  提示：已有账户权限并不意味着主机检查已经结束；留意只能从本机访问的服务。
answer: "TTP{o7hj2vairvcsl52q}"
match: trim
~~~

~~~quiz
title: 阶段验证 B
kind: flag
prompt: |
  提交本阶段要求的 Flag。
  提示：内部应用返回的调试信息，可能包含比页面本身更多的环境线索。
answer: "TTP{ybgllcito7riarc5}"
match: trim
~~~
