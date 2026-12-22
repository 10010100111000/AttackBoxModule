const http = require("node:http");

const request = http.get(
  { hostname: "127.0.0.1", port: 80, path: "/health", timeout: 3000, headers: { Host: "headerlab.test" } },
  (response) => {
    let body = "";
    response.setEncoding("utf8");
    response.on("data", (chunk) => { body += chunk; });
    response.on("end", () => {
      if (response.statusCode !== 200 || body.trim() !== "ok") process.exit(1);
      process.exit(0);
    });
  }
);
request.on("timeout", () => request.destroy(new Error("timeout")));
request.on("error", () => process.exit(1));
