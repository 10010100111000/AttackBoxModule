# Bike 靶机实战：从邮件表单到 Handlebars 模板注入

> TryToPwn 技术实战系列 · Bike · Web / SSTI · 基于 AttackBoxModule 源码核对
>
> 在线练习：[TryToPwn](https://trytopwn.com/)（Bike 的独立靶机链接待网站上架记录确认后补充）
>
> 说明：本文分析的是 TryToPwn 重建版 Bike，而非声称与 HTB 原版逐字节一致。文中的命令与行为依据仓库源码及现有 Writeup 核对；本轮没有重新启动镜像执行实测，实际响应仍应以部署实例为准。

## 1. 目标与环境

Bike 是一个提供邮件通知表单的 Web 靶机。当前构建使用 Node.js 20、Express 4.18.2、Handlebars 4.1.1，容器开放 80/tcp 和 22/tcp。SSH 仅用于展示可枚举的 banner，登录认证被禁用，因此主要入口是 Web 表单。

源码依据：

- `labs/bike/Dockerfile`：基础镜像、服务端口、启动方式；
- `labs/bike/package.json`：Express 与 Handlebars 的固定依赖版本；
- `labs/bike/server.js`：表单处理与模板编译；
- `labs/bike/start.sh`：运行进程；
- `challenges/bike/writeup.md`：已有攻击路径说明（作为待实测交叉材料，而非独立证明）。

## 2. 信息收集与正常业务

用平台分配的目标地址替换 `<TARGET>`：

```bash
curl -i http://<TARGET>:80/
curl -i -X POST http://<TARGET>:80/ --data-urlencode 'email=analyst@example.test'
```

`GET /` 返回通知表单；`POST /` 读取 `email` 字段并生成结果页面。普通邮箱回显本身不意味着模板注入。

## 3. 从源码定位 SSTI

在 `labs/bike/server.js` 的 `render(email)` 中，服务端先构造包含输入的 HTML：

```javascript
const resultHtml = hasEmail ? `<p class="result">We will contact you at: ${email}</p>` : '';
// resultHtml 被放入 tpl 后：
return handlebars.compile(tpl)({});
```

危险边界在于：**不可信输入先被拼进模板源码，随后整个模板被编译**。输入不再只是待显示的数据，其中的 Handlebars 表达式会参与解析。

可以使用解析探针：

```bash
curl -i -X POST http://<TARGET>:80/ --data-urlencode 'email={{7*7}}'
```

Handlebars 并非 Jinja2，不能据此期待 `49`。现有 Writeup 记录该表达式在重建环境触发 500 与编译器错误堆栈；本轮未重新运行该请求，故不将响应写成新验证结果。

## 4. 为什么旧版 Handlebars 重要

`package.json` 将 Handlebars 固定为 `4.1.1`。已有 Writeup 记录了利用 `lookup` 访问构造器，再经 JavaScript `Function` 构造器及 Node.js 模块加载机制达到命令执行的路径。此处的关键不是“模板自带执行命令的功能”，而是旧版本对象属性访问和模板上下文调用的组合。

相关安全公告：<https://github.com/advisories/GHSA-q42p-pg8m-cqh6>。

完整攻击链的利用脚本与参数应当以对应已发布版本的仓库文件为准；本文暂不复制未经本轮独立执行的完整 payload 或终端结果。

## 5. 权限边界与最终目标

当前 Dockerfile 没有使用 `USER` 切换到低权限账户。已有 Writeup 指出启动脚本直接执行 Node.js Web 进程，因此在该配置下，模板层获得的命令执行能力会继承 Web 进程的 root 身份。这里不是独立的“普通用户 → 本地提权”两阶段攻击链。

Dockerfile 将 Flag 种子复制到容器的 `/root/flag.txt`。实际 Flag 值不应在推广文章中公开。读者应在 TryToPwn 的隔离实例中完成验证并提交答案。

## 6. 修复思路

第一，固定模板源码，将邮箱作为上下文数据传入，而不是先拼接再编译。第二，升级存在已知安全问题的模板引擎并维持安全的属性访问限制。第三，Web 服务使用低权限账户运行；不要向客户端回显内部异常堆栈。上述措施分别作用于漏洞根因、组件风险和漏洞发生后的权限影响。

## 7. 亲自验证

本文提供的是可审计的源码分析，不是平台上的自动完成证明。打开 [TryToPwn](https://trytopwn.com/)，选择 Bike 靶机，在授权的隔离环境内重复信息收集、模板注入探测和权限确认。独立靶机直达链接需要与实际后台记录核对后补入。

---

**发布核对记录（编辑用，正式跨平台发布时可删除）**

- 已核对：`labs/bike/Dockerfile`、`labs/bike/package.json`、`labs/bike/server.js`、`labs/bike/README.md`、`labs/bike/writeup.md`、`challenges/bike/writeup.md`。
- 镜像清单：`catalog/lab-images.json` 登记 `bike-v1.0.0` 及 Digest；这只能证明镜像发布记录，不能证明当前网站已上架。
- 待核：Bike 网站实际可启动状态、独立靶机 URL、对应发布镜像的运行时响应、完整利用脚本的本轮实测。
