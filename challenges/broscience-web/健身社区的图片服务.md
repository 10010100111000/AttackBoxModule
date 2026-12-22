---
category: Web Security
level: medium
lab: broscience
summary: 一个健身社区的文章、账户和图片服务一直运行正常，但最近有人发现网站处理用户偏好和图片资源的方式值得重新检查。
tags:
  - Path Traversal
  - Insecure Deserialization
---

这个社区网站积累了不少训练文章和用户资料。维护人员希望确认公开页面背后的文件处理与账户状态是否可靠。请从站点本身开始调查，找到能够证明你已取得 Web 服务端执行能力的 Flag。

~~~quiz
title: 账户激活随机数初始化
kind: question
prompt: |
  注册流程使用 PHP 的哪个函数初始化激活码生成器？
answer: "srand"
match: trim
hint: |
  先确认注册后账户为什么仍无法登录，再沿着激活流程检查生成激活码的函数。
~~~

~~~quiz
title: PHP 反序列化触发的魔术方法
kind: question
prompt: |
  PHP 在 unserialize() 恢复对象时，会自动调用哪个常见魔术方法？
answer: "__wakeup"
match: trim
hint: |
  从反序列化对象的生命周期入手，检查类中定义的恢复后回调。
~~~

~~~quiz
title: Web 服务端执行 Flag
kind: flag
prompt: |
  取得 Web 服务端执行能力后，提交对应的完整 Flag。
answer: "TTP{m7q2v5n6c4r6x7kp}"
match: trim
hint: |
  留意文章图片是通过哪个 PHP 页面加载的；观察它如何处理传入的路径，以及登录后的主题偏好如何保存。
~~~
