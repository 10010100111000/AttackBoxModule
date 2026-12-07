package com.trytopwn.principal.security;

import jakarta.annotation.PostConstruct;
import org.springframework.http.HttpStatus;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;
import org.springframework.web.server.ResponseStatusException;

import javax.crypto.SecretKeyFactory;
import javax.crypto.spec.PBEKeySpec;
import java.security.MessageDigest;
import java.security.SecureRandom;
import java.util.Base64;

@Service
public class AccountService {
    private static final int ITERATIONS = 150_000;
    private static final int KEY_BITS = 256;
    private static final SecureRandom RANDOM = new SecureRandom();

    private final JdbcTemplate jdbc;

    public AccountService(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    @PostConstruct
    void seedTrainingAccounts() {
        seed("analyst", "Analyst!2026", "ROLE_USER");
        seed("manager", "Manager!2026", "ROLE_MANAGER");
    }

    public Account authenticate(String username, String password) {
        if (username == null || password == null || username.length() > 80 || password.length() > 200) {
            throw new ResponseStatusException(HttpStatus.UNAUTHORIZED, "Invalid username or password");
        }
        var rows = jdbc.query(
            "SELECT username, password_salt, password_hash, role FROM accounts WHERE username = ?",
            (rs, rowNum) -> new Account(
                rs.getString("username"),
                rs.getString("password_salt"),
                rs.getString("password_hash"),
                rs.getString("role")
            ),
            username
        );
        if (rows.isEmpty()) {
            throw new ResponseStatusException(HttpStatus.UNAUTHORIZED, "Invalid username or password");
        }
        Account account = rows.get(0);
        byte[] salt = Base64.getDecoder().decode(account.passwordSalt());
        byte[] expected = Base64.getDecoder().decode(account.passwordHash());
        byte[] actual = derive(password, salt);
        if (!MessageDigest.isEqual(expected, actual)) {
            throw new ResponseStatusException(HttpStatus.UNAUTHORIZED, "Invalid username or password");
        }
        return account;
    }

    private void seed(String username, String password, String role) {
        Integer count = jdbc.queryForObject(
            "SELECT COUNT(*) FROM accounts WHERE username = ?", Integer.class, username
        );
        if (count != null && count > 0) return;

        byte[] salt = new byte[16];
        RANDOM.nextBytes(salt);
        byte[] hash = derive(password, salt);
        jdbc.update(
            "INSERT INTO accounts(username, password_salt, password_hash, role) VALUES (?, ?, ?, ?)",
            username,
            Base64.getEncoder().encodeToString(salt),
            Base64.getEncoder().encodeToString(hash),
            role
        );
    }

    private byte[] derive(String password, byte[] salt) {
        PBEKeySpec spec = new PBEKeySpec(password.toCharArray(), salt, ITERATIONS, KEY_BITS);
        try {
            return SecretKeyFactory.getInstance("PBKDF2WithHmacSHA256")
                .generateSecret(spec).getEncoded();
        } catch (Exception e) {
            throw new IllegalStateException("Unable to verify account credentials", e);
        } finally {
            spec.clearPassword();
        }
    }

    public record Account(String username, String passwordSalt, String passwordHash, String role) {}
}
