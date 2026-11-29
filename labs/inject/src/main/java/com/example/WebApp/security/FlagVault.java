package com.example.WebApp.security;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

@Component
public class FlagVault {
    private static volatile String webGoal;

    public FlagVault(@Value("\${inject.flag.path:/opt/inject/flags/web.txt}") String flagPath) throws IOException {
        Path seed = Paths.get(flagPath);
        webGoal = new String(Files.readAllBytes(seed), StandardCharsets.UTF_8).trim();
        Files.delete(seed);
    }

    public static String reveal() {
        if (webGoal == null || webGoal.isEmpty()) {
            throw new IllegalStateException("Web goal is not initialized");
        }
        return webGoal;
    }
}
