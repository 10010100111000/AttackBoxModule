# PG Pebbles

> Linux Docker 重建版，使用真实历史软件组件。它不是 OffSec 官方镜像；80 端口的 Pebbles 登录页属于行为重建。

## 运行组件

| 端口 | 组件 / 用途 |
|---|---|
| 21 | vsftpd |
| 22 | OpenSSH |
| 80 | Apache 2.4.18、PHP 7.0、Pebbles 登录页 |
| 3305 | Apache 2.4.18、PHP 7.0、ZoneMinder 1.29.0 |
| 8080 | Apache 反向代理、Tomcat 9.0.30、ZoneMinder 路由 |
| 3306 | MySQL 5.7，仅监听容器 loopback |
| 8009 | Tomcat AJP，仅监听容器 loopback |
| 18080 | Tomcat HTTP 后端，仅监听容器 loopback |

ZoneMinder 软件包固定为 `1.29.0+dfsg-1ubuntu2`。运行环境保留 Ubuntu 16.04 userspace、PHP 7.0、MySQL 5.7、Apache、Java 8 和 Tomcat 9.0.30。

## 构建与启动

仅在隔离的 Lab Docker 主机上运行，不要将该镜像直接暴露到公网：

```bash
$ cd labs/pebbles
$ docker build --pull -t ttp-pebbles:dev .
$ docker run --rm -d --name pebbles-local --memory 1536m --pids-limit 512 \
  -p 127.0.0.1:2121:21 -p 127.0.0.1:2222:22 \
  -p 127.0.0.1:8081:80 -p 127.0.0.1:3305:3305 \
  -p 127.0.0.1:8080:8080 ttp-pebbles:dev
$ docker inspect --format '{{.State.Health.Status}}' pebbles-local
```

## 检查

普通服务和容器健康检查：

```bash
$ bash tests/service-smoke.sh ttp-pebbles:dev
```

从独立网络容器检查外部服务可见性：

```bash
$ bash tests/remote-recon.sh ttp-pebbles:dev
```

完整玩家路径由 `.github/workflows/pebbles-e2e.yml` 验证：一个全新目标容器和一个独立攻击容器，从服务发现开始，通过 ZoneMinder SQLi、PHP 命令执行、HTTP UDF 传输、MySQL 插件安装取得 Root Flag。PR 修改本 Lab、Challenge、Flag 生成器或该工作流时会触发该验证。

## Flag

Pebbles 只有一个最终目标：读取 `/root/proof.txt`。没有额外虚构 User Flag。

发布 Flag 固定在版本 Manifest 中，并同步到 `labs/pebbles/flags/root.txt` 和 Challenge 的 `quiz.answer`。使用 `scripts/generate_pebbles_release.py --version <版本>` 在 PR 分支生成或复用版本产物；同一版本重复执行会复用已有 Manifest。Dockerfile 将 Flag 烘焙进镜像，EntryPoint 只检查文件并设置 root 所有权及 0600 权限，不在运行时生成、轮换或注入 Flag。

## 运行边界

- 一个 Lab 镜像对应一个目标容器；所有目标服务共享该容器的网络命名空间。
- MySQL 在容器内以 UID 0 运行是本题刻意保留的漏洞条件，不代表获得宿主机 root。
- 不使用 privileged 容器、宿主机目录挂载、Docker Socket 或宿主机 root。
- CI 测试 UDF 只在独立攻击端镜像中构建，不包含在发布目标镜像中。
- Tomcat、MySQL 和 AJP 的内部监听端口不对攻击端网络开放。

内部研究、源码对照和验收记录见 [reports/pebbles/review.md](../../reports/pebbles/review.md)。玩家解题过程见 [Camera Database Writeup](../../challenges/camera-database/writeup.md)。
