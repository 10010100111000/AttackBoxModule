package com.trytopwn.principal.security;

import jakarta.annotation.PostConstruct;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Component;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;

@Component
public class FlagVault {
    @Value("${principal.flag.path:/opt/principal/flags/web.txt}")
    private String flagPath;

    private final JdbcTemplate jdbc;
    private String flag;

    public FlagVault(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    @PostConstruct
    void load() {
        try {
            jdbc.execute("CREATE TABLE IF NOT EXISTS application_secrets ("
                + "secret_key VARCHAR(64) PRIMARY KEY, secret_value VARCHAR(256) NOT NULL)");

            List<String> stored = jdbc.query(
                "SELECT secret_value FROM application_secrets WHERE secret_key = ?",
                (rs, rowNum) -> rs.getString(1),
                "web_flag"
            );
            if (!stored.isEmpty()) {
                String value = stored.get(0);
                validate(value);
                Files.deleteIfExists(Path.of(flagPath));
                this.flag = value;
                return;
            }

            Path seed = Path.of(flagPath);
            String value = Files.readString(seed).trim();
            validate(value);
            jdbc.update(
                "INSERT INTO application_secrets(secret_key, secret_value) VALUES (?, ?)",
                "web_flag",
                value
            );
            Files.delete(seed);
            this.flag = value;
        } catch (Exception e) {
            throw new IllegalStateException("Unable to initialize the configured Web Flag", e);
        }
    }

    private void validate(String value) {
        if (value == null || !value.matches("TTP\\{[a-z0-9_]+\\}")) {
            throw new IllegalStateException("The configured Web Flag has an invalid format");
        }
    }

    public String value() {
        if (flag == null) throw new IllegalStateException("FlagVault is not initialized");
        return flag;
    }

    public boolean ready() {
        return flag != null;
    }
}
