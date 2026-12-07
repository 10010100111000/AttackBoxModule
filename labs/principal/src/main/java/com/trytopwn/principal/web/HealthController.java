package com.trytopwn.principal.web;

import com.trytopwn.principal.security.FlagVault;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class HealthController {
    private final JdbcTemplate jdbc;
    private final FlagVault flags;

    public HealthController(JdbcTemplate jdbc, FlagVault flags) {
        this.jdbc = jdbc;
        this.flags = flags;
    }

    @GetMapping("/health")
    public String health() {
        Integer value = jdbc.queryForObject("SELECT 1", Integer.class);
        return flags.ready() && Integer.valueOf(1).equals(value) ? "ok" : "starting";
    }
}
