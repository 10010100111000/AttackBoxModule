#!/usr/bin/env bash
set -euo pipefail

http_check() {
  node -e '
    const http = require("http");
    const port = Number(process.argv[1]);
    const req = http.get({ host: "127.0.0.1", port, path: "/" }, (res) => {
      res.resume();
      process.exit(res.statusCode === 200 ? 0 : 1);
    });
    req.setTimeout(1500, () => req.destroy(new Error("HTTP healthcheck timeout")));
    req.on("error", () => process.exit(1));
  ' "$1"
}

http_check 80
http_check 3000
bash -c 'echo > /dev/tcp/127.0.0.1/22'
bash -c 'echo > /dev/tcp/127.0.0.1/3306'
