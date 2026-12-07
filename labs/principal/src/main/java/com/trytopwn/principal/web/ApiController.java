package com.trytopwn.principal.web;

import com.trytopwn.principal.security.AccountService;
import com.trytopwn.principal.security.AuthenticatedUser;
import com.trytopwn.principal.security.FlagVault;
import com.trytopwn.principal.security.JwtService;
import org.springframework.http.HttpStatus;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;

import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api")
public class ApiController {
    private static final String DEPLOYMENT_CREDENTIAL = "D3pl0y_$$H_Now42!";

    private final AccountService accounts;
    private final JwtService jwt;
    private final JdbcTemplate jdbc;
    private final FlagVault flags;

    public ApiController(AccountService accounts, JwtService jwt, JdbcTemplate jdbc, FlagVault flags) {
        this.accounts = accounts;
        this.jwt = jwt;
        this.jdbc = jdbc;
        this.flags = flags;
    }

    @GetMapping("/auth/jwks")
    public Map<String, Object> jwks() {
        return jwt.publicJwks();
    }

    @PostMapping("/auth/login")
    public Map<String, Object> login(@RequestBody LoginRequest request) {
        AccountService.Account account = accounts.authenticate(request.username(), request.password());
        String email = account.username() + "@principal.corp";
        String token = jwt.issueToken(account.username(), account.role(), email);
        return Map.of(
            "token", token,
            "tokenType", "Bearer",
            "expiresIn", 3600,
            "user", Map.of("username", account.username(), "role", account.role(), "email", email)
        );
    }

    @GetMapping("/announcements")
    public List<Map<String, Object>> announcements() {
        return jdbc.queryForList(
            "SELECT id AS \"id\", title AS \"title\", body AS \"body\", "
                + "published_on AS \"published_on\" FROM announcements ORDER BY published_on DESC, id DESC"
        );
    }

    @GetMapping("/dashboard")
    public Map<String, Object> dashboard(@RequestHeader(value = "Authorization", required = false) String authorization) {
        AuthenticatedUser user = requireUser(authorization);
        Map<String, Object> employee = employee(user.username());
        Integer employeeCount = jdbc.queryForObject("SELECT COUNT(*) FROM employees", Integer.class);
        Integer openReviews = jdbc.queryForObject(
            "SELECT COUNT(*) FROM security_audit_records WHERE status <> 'CLOSED'", Integer.class
        );
        return Map.of(
            "user", Map.of(
                "username", user.username(),
                "displayName", employee.get("display_name"),
                "role", user.role(),
                "department", employee.get("department")
            ),
            "metrics", Map.of(
                "employees", employeeCount == null ? 0 : employeeCount,
                "openReviews", openReviews == null ? 0 : openReviews,
                "announcements", announcements().size()
            ),
            "capabilities", Map.of(
                "directory", user.canViewDirectory(),
                "settings", user.isAdministrator(),
                "profile", true
            )
        );
    }

    @GetMapping("/users")
    public Map<String, Object> users(
        @RequestHeader(value = "Authorization", required = false) String authorization,
        @RequestParam(name = "q", defaultValue = "") String query
    ) {
        AuthenticatedUser user = requireUser(authorization);
        requireDirectoryAccess(user);
        String search = query.trim();
        if (search.length() > 80) search = search.substring(0, 80);

        StringBuilder sql = new StringBuilder(
            "SELECT username AS \"username\", display_name AS \"display_name\", "
                + "email AS \"email\", department AS \"department\", title AS \"title\", "
                + "account_role AS \"role\", location AS \"location\", note AS \"note\" "
                + "FROM employees WHERE "
                + "(LOWER(username) LIKE ? OR LOWER(display_name) LIKE ? OR LOWER(department) LIKE ?)"
        );
        String pattern = "%" + search.toLowerCase() + "%";
        if (user.hasRole("ROLE_MANAGER")) {
            sql.append(" AND department = (SELECT department FROM employees WHERE username = ?)");
            List<Map<String, Object>> rows = jdbc.queryForList(
                sql.toString(), pattern, pattern, pattern, user.username()
            );
            return Map.of("users", rows, "count", rows.size());
        }
        List<Map<String, Object>> rows = jdbc.queryForList(sql.toString(), pattern, pattern, pattern);
        return Map.of("users", rows, "count", rows.size());
    }

    @GetMapping("/profile")
    public Map<String, Object> profile(@RequestHeader(value = "Authorization", required = false) String authorization) {
        AuthenticatedUser user = requireUser(authorization);
        return employee(user.username());
    }

    @PutMapping("/profile")
    public Map<String, Object> updateProfile(
        @RequestHeader(value = "Authorization", required = false) String authorization,
        @RequestBody ProfileUpdate update
    ) {
        AuthenticatedUser user = requireUser(authorization);
        String displayName = update.displayName() == null ? "" : update.displayName().trim();
        if (displayName.length() < 2 || displayName.length() > 80) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Display name must contain 2 to 80 characters");
        }
        int changed = jdbc.update(
            "UPDATE employees SET display_name = ? WHERE username = ?", displayName, user.username()
        );
        if (changed != 1) {
            throw new ResponseStatusException(HttpStatus.NOT_FOUND, "Profile not found");
        }
        return employee(user.username());
    }

    @GetMapping("/settings")
    public Map<String, Object> settings(@RequestHeader(value = "Authorization", required = false) String authorization) {
        AuthenticatedUser user = requireUser(authorization);
        requireAdministrator(user);

        Map<String, Object> audit = jdbc.queryForMap(
            "SELECT id AS \"id\", title AS \"title\", classification AS \"classification\", "
                + "details AS \"details\", status AS \"status\", owner AS \"owner\" "
                + "FROM security_audit_records WHERE id = 'SEC-2026-041'"
        );
        audit.put("flag", flags.value());

        return Map.of(
            "platform", "Principal Internal Platform",
            "security", Map.of(
                "authFramework", "pac4j-jwt",
                "authFrameworkVersion", jwt.version(),
                "tokenEncryption", "RSA-OAEP-256 / A256GCM",
                "innerSignature", "RS256",
                "jwksEndpoint", "/api/auth/jwks",
                "encryptionKey", DEPLOYMENT_CREDENTIAL,
                "tokenExpiry", 3600,
                "sessionManagement", "stateless"
            ),
            "infrastructure", Map.of(
                "sshCertAuth", "enabled",
                "sshCaPath", "/opt/principal/ssh/",
                "database", "H2 (embedded)",
                "notes", "Deployment access is managed through OpenSSH user certificates."
            ),
            "auditRecord", audit
        );
    }

    private AuthenticatedUser requireUser(String authorization) {
        if (authorization == null || !authorization.startsWith("Bearer ")) {
            throw new ResponseStatusException(HttpStatus.UNAUTHORIZED, "Authentication required");
        }
        return jwt.authenticate(authorization.substring(7).trim());
    }

    private void requireDirectoryAccess(AuthenticatedUser user) {
        if (!user.canViewDirectory()) {
            throw new ResponseStatusException(HttpStatus.FORBIDDEN, "The employee directory requires manager access");
        }
    }

    private void requireAdministrator(AuthenticatedUser user) {
        if (!user.isAdministrator()) {
            throw new ResponseStatusException(HttpStatus.FORBIDDEN, "Administrator role required");
        }
    }

    private Map<String, Object> employee(String username) {
        try {
            return jdbc.queryForMap(
                "SELECT username AS \"username\", display_name AS \"display_name\", "
                    + "email AS \"email\", department AS \"department\", title AS \"title\", "
                    + "location AS \"location\", note AS \"note\" FROM employees WHERE username = ?",
                username
            );
        } catch (org.springframework.dao.EmptyResultDataAccessException e) {
            throw new ResponseStatusException(HttpStatus.NOT_FOUND, "Employee record not found");
        }
    }

    public record LoginRequest(String username, String password) {}
    public record ProfileUpdate(String displayName) {}
}
