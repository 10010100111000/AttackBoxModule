---
category: Web Security
level: medium
lab: htb-time
summary: 一款在线 JSON 验证服务最近开始返回异常的 Java 错误信息。请检查它处理外部数据的方式，并确认服务端是否存在可被利用的安全问题。
tags:
  - Insecure Deserialization
---

这项在线服务原本只负责整理和校验 JSON 数据。最近，维护人员收到了一些验证结果异常的反馈。请从公开页面入手，调查服务端对提交内容的处理方式，并取得能够证明问题影响的 Flag。

~~~quiz
title: JSON 验证异常暴露的处理库
kind: question
prompt: |
  提交普通 JSON 对象后，异常信息中的 MismatchedInputException 属于哪个 JSON 处理库？
answer: "Jackson"
match: trim
hint: |
  留意完整异常类名中的包路径与组件名称。
~~~

~~~quiz
title: 缺失的多态类型信息格式
kind: question
prompt: |
  验证器提示 java.lang.Object 缺少类型信息时，异常要求的 Jackson 包装格式是什么？
answer: "As.WRAPPER_ARRAY"
match: trim
hint: |
  普通 JSON 对象与带类型元数据的数组会产生不同的验证结果，关注异常中对数组结构的描述。
~~~

~~~quiz
title: 在线验证服务的执行证明
kind: flag
prompt: |
  取得在线 JSON 验证服务的服务端执行权限后，提交该执行上下文能够读取的完整 Flag。
answer: "TTP{ry7tuyuorrrzyppj}"
match: trim
hint: |
  先确认命令执行时使用的系统身份，再检查该身份能够读取的用户资料。
~~~
