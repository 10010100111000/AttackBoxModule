# HeaderLab

**定位：** 自研企业协作/运维教学应用，专门训练 HTTP Header 信任边界、代理行为、缓存和协议处理问题。  
**运行形态：** 一个 Docker 镜像、一个容器；Nginx 作为真实入口，Node.js/Express 提供业务应用，SQLite 保存业务数据。  
**当前状态：** 首个实现阶段进行中；业务模型、初始 Seed、基础页面和第一批 Header 场景正在实现。尚未声明可发布或 E2E 通过。

## 当前业务模块

- 员工账号、登录和账号恢复
- 团队、项目和任务
- 团队文件记录
- 公告与站内通知
- 管理后台、审计日志和账号恢复队列
- 私有员工资料 API

## 初始数据

首次启动时由 `seed.js` 幂等初始化 SQLite：
- 2 个团队、4 个用户（员工、经理、管理员）
- 2 个项目、3 个任务
- 2 条公告、2 条通知、2 条文件记录、1 个 Webhook
- 员工私有资料和管理员审计视图所需的关联数据

教学账号仅用于隔离靶场，不得复用真实凭据。正式数据数量、关系、初始化幂等性和页面可见性必须由自动化验收测试验证。

## 组件

- Node.js 26.14.0
- Express 4.22.1
- EJS 3.1.10
- better-sqlite3 12.10.0
- Nginx（容器入口与真实代理缓存）
- Supervisor（管理同容器内的 Nginx 与 Node 进程）

## 运行

```bash
docker build -t headerlab:dev labs/headerlab
docker run --rm -p 8080:80 headerlab:dev
```

打开 `http://127.0.0.1:8080/`。默认登录页列出隔离教学账号。

## 当前教学机制（开发中）

1. Host / X-Forwarded-Host 影响账号恢复链接和公告 canonical URL。
2. X-Forwarded-For 影响应用记录的客户端地址及登录失败计数。
3. Origin 后缀匹配影响员工私有资料 API 的 CORS 响应。
4. 管理审计视图展示请求 User-Agent；相关输出编码场景仅用于隔离训练。

以上是当前实现中的训练机制，不应被描述为某个产品 CVE 的原版源码复现。正式 Challenge 和 Flag 只有在真实浏览器/HTTP 利用路径完成验证后才定稿。

## 暂未纳入

HTTP/2 请求走私、CL/TE desync、WebSocket 跨站劫持等依赖多解析器或真实协议协商的专题，必须等真实 Nginx/后端组合和专门测试可稳定复现后再决定；不以模拟接口替代。
