# Cat acceptance tests

The current workflow validates the single target image, startup, normal PHP routes, exposed Git history, real Gitea 1.22.0, local-only service bindings, SQLite initialization, Flag permissions and resource usage.

The complete player-path browser/SQLite/SSH/SMTP/Gitea chain is not yet accepted. Do not mark Cat as full-chain E2E until a separate non-root player client proves each stage against the one running target and matches all three release Flags.
