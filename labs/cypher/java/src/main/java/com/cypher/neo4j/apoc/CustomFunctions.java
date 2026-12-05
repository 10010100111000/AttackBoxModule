package com.cypher.neo4j.apoc;

import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.util.Arrays;
import java.util.Locale;
import java.util.concurrent.TimeUnit;
import java.util.stream.Stream;

import org.neo4j.procedure.Description;
import org.neo4j.procedure.Name;
import org.neo4j.procedure.Procedure;
import org.neo4j.procedure.Mode;

public class CustomFunctions {
    @Procedure(name = "custom.getUrlStatusCode", mode = Mode.READ)
    @Description("Returns the HTTP status code for the given URL as a string")
    public Stream<StringOutput> getUrlStatusCode(@Name("url") String url) throws Exception {
        if (!url.toLowerCase(Locale.ROOT).startsWith("http://")
                && !url.toLowerCase(Locale.ROOT).startsWith("https://")) {
            url = "https://" + url;
        }

        // Deliberately vulnerable, matching the public Cypher machine's
        // custom procedure: the URL is concatenated into a shell command.
        String[] command = {
            "/bin/sh", "-c",
            "curl -s -o /dev/null --connect-timeout 1 -w %{http_code} " + url
        };
        System.out.println("Command: " + Arrays.toString(command));
        Process process = Runtime.getRuntime().exec(command);

        BufferedReader inputReader = new BufferedReader(
            new InputStreamReader(process.getInputStream())
        );
        BufferedReader errorReader = new BufferedReader(
            new InputStreamReader(process.getErrorStream())
        );
        StringBuilder errorOutput = new StringBuilder();
        while (true) {
            String line = errorReader.readLine();
            if (line == null) break;
            errorOutput.append(line).append("\n");
        }

        String statusCode = inputReader.readLine();
        boolean exited = process.waitFor(10L, TimeUnit.SECONDS);
        if (!exited) {
            process.destroyForcibly();
            statusCode = "0";
            System.err.println("Process timed out after 10 seconds");
        } else if (process.exitValue() != 0 && statusCode == null) {
            statusCode = "0";
            System.err.println("Process exited with code " + process.exitValue());
        }

        if (errorOutput.length() > 0) {
            System.err.println("Error output:\n" + errorOutput);
        }
        return Stream.of(new StringOutput(statusCode == null ? "0" : statusCode));
    }

    public static class StringOutput {
        public String statusCode;

        public StringOutput(String statusCode) {
            this.statusCode = statusCode;
        }
    }
}
