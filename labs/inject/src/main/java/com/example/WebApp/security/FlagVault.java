package com.example.WebApp.security;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;

import org.springframework.stereotype.Component;

@Component
public class FlagVault {
    private static volatile String webGoal;

    public FlagVault() throws IOException {
        Path seed = Paths.get(System.getProperty("inject.flag.path", "/run/inject/web.txt"));
        webGoal = new String(Files.readAllBytes(seed), StandardCharsets.UTF_8).trim();
        // Keep the baked release seed out of the filesystem after the application has loaded.
        Files.delete(seed);
    }

    public static String reveal() {
        if (webGoal == null || webGoal.isEmpty()) {
            throw new IllegalStateException("Web goal is not initialized");
        }
        return webGoal;
    }

    public static boolean ready() {
        return webGoal != null && !webGoal.isEmpty();
    }
}
