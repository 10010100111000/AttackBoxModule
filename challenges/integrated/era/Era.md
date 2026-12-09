---
summary: 设计工作室希望核对资料协作、账户使用与主机维护之间的权限边界。
level: medium
lab: era
---

# Era

设计工作室使用网站和文件平台处理日常资料，并维护文件传输与主机运维服务。本练习要求核对这些业务与账户的权限范围。

## 实验访问

将平台分配的目标 IP 映射到本地实验域名 `era.test` 和 `file.era.test`。公开网站入口为 `http://era.test/`。

## 提交范围

- 提交文件平台归档材料中的完整 Archive Flag。
- 提交文件平台管理员业务区域中的完整 Identity Flag。
- 提交文件传输服务部署资料中的完整 FTP Flag。
- 提交主机普通系统用户持有的完整 User Flag。
- 提交主机系统管理员持有的完整 Root Flag。

每个提交框对应独立的业务区域或账户身份，请按实际取得的标记归属提交。

~~~quiz
title: Archive Access Flag
kind: flag
prompt: |
  提交文件平台归档材料中的完整 Archive Flag。
answer: "TTP{4rht22etlbor44mu}"
match: trim
hint: 比较文件展示的业务范围与实际可访问范围。
~~~


~~~quiz
title: Identity Recovery Flag
kind: flag
prompt: |
  提交文件平台管理员业务区域中的完整 Identity Flag。
answer: "TTP{v474xfgkr6kn7sou}"
match: trim
hint: 观察账户维护操作与身份之间的关联。
~~~


~~~quiz
title: Credential Discovery Flag
kind: flag
prompt: |
  提交文件传输服务部署资料中的完整 FTP Flag。
answer: "TTP{37ccqul6fhuaste7}"
match: trim
hint: 比较不同业务服务的账户使用范围。
~~~


~~~quiz
title: Local Access Flag
kind: flag
prompt: |
  提交主机普通系统用户持有的完整 User Flag。
answer: "TTP{4t5ieypauufs2rbt}"
match: trim
hint: 留意文件平台功能和主机访问之间的关系。
~~~


~~~quiz
title: Signature Audit Flag
kind: flag
prompt: |
  提交主机系统管理员持有的完整 Root Flag。
answer: "TTP{q7ffyssqih7xosbr}"
match: trim
hint: 比较维护功能的检查结果与其信任的内容。
~~~
