---
category: Web Security
tags:
  - CSRF
  - OAuth
summary: 对 Oouch Community Services 的 Web 应用进行安全测试，检查成员账户与外部身份服务之间的信任边界。
level: hard
lab: oouch
---

# Oouch Web

你受委托对 Oouch Community Services 开展 Web 应用安全测试。请从公开的 Web 应用入口开始，自行完成信息收集、功能分析与安全测试，评估应用之间的信任边界，并取得管理员专属区域中的 Flag。

**访问入口：**

- Consumer：`http://consumer.oouch.test:5000/`
- Authorization：`http://auth.oouch.test:8000/`

**访问配置：**

将下面的记录添加到攻击机的 hosts 文件，并将 `<TARGET_IP>` 替换为当前靶机 IP：

```text
<TARGET_IP> consumer.oouch.test auth.oouch.test
```

本题仅考察 Web 应用，不需要通过 FTP 或 SSH 获取初始访问权限。

~~~quiz
title: 获取管理员专属区域的 Flag
kind: flag
prompt: |
  提交管理员专属区域中显示的完整 Flag。
answer: "TTP{2b5d7f901a3c6e8f}"
match: trim
~~~
