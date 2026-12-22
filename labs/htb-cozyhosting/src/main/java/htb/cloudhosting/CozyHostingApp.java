package htb.cloudhosting;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.time.Instant;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.concurrent.TimeUnit;
import java.util.regex.Pattern;

import org.springframework.boot.ApplicationArguments;
import org.springframework.boot.ApplicationRunner;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.scheduling.annotation.EnableScheduling;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.security.authentication.AuthenticationProvider;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContext;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.security.core.userdetails.User;
import org.springframework.security.core.userdetails.UserDetails;
import org.springframework.security.core.userdetails.UserDetailsService;
import org.springframework.security.core.userdetails.UsernameNotFoundException;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.security.web.SecurityFilterChain;
import org.springframework.security.web.context.HttpSessionSecurityContextRepository;
import org.springframework.session.FindByIndexNameSessionRepository;
import org.springframework.session.Session;
import org.springframework.session.jdbc.config.annotation.web.http.EnableJdbcHttpSession;
import org.springframework.session.web.http.CookieSerializer;
import org.springframework.session.web.http.DefaultCookieSerializer;
import org.springframework.stereotype.Component;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.servlet.mvc.support.RedirectAttributes;

@SpringBootApplication
@EnableScheduling
@EnableJdbcHttpSession
public class CozyHostingApp {
    public static void main(String[] args) {
        SpringApplication.run(CozyHostingApp.class, args);
    }

    @Bean
    PasswordEncoder passwordEncoder() {
        return new BCryptPasswordEncoder();
    }

    @Bean
    UserDetailsService userDetailsService(JdbcTemplate jdbc) {
        return username -> {
            try {
                return jdbc.queryForObject(
                    "SELECT name, password, role FROM users WHERE name = ?",
                    (rs, row) -> User.withUsername(rs.getString("name"))
                        .password(rs.getString("password"))
                        .roles(rs.getString("role").toUpperCase(Locale.ROOT))
                        .build(),
                    username
                );
            } catch (org.springframework.dao.EmptyResultDataAccessException ex) {
                throw new UsernameNotFoundException(username, ex);
            }
        };
    }

    @Bean
    SecurityFilterChain securityFilterChain(HttpSecurity http) throws Exception {
        http.authorizeHttpRequests(auth -> auth
                .requestMatchers("/", "/index", "/login", "/css/**", "/vendor/**",
                    "/actuator/**", "/error", "/favicon.ico").permitAll()
                .requestMatchers("/admin", "/addhost", "/executessh").authenticated()
                .anyRequest().permitAll())
            .formLogin(form -> form
                .loginPage("/login")
                .defaultSuccessUrl("/admin", true)
                .permitAll())
            .logout(logout -> logout
                .logoutUrl("/logout")
                .logoutSuccessUrl("/")
                .invalidateHttpSession(true)
                .deleteCookies("JSESSIONID"));
        return http.build();
    }

    @Bean
    CookieSerializer cookieSerializer() {
        DefaultCookieSerializer serializer = new DefaultCookieSerializer();
        serializer.setCookieName("JSESSIONID");
        serializer.setCookiePath("/");
        serializer.setUseHttpOnlyCookie(true);
        serializer.setSameSite("Lax");
        return serializer;
    }
}

@Controller
class CozySiteController {
    private static final Pattern HOST_PATTERN =
        Pattern.compile("[A-Za-z0-9][A-Za-z0-9.-]{0,252}");

    private final JdbcTemplate jdbc;

    CozySiteController(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    @GetMapping({"/", "/index"})
    String index() {
        return "index";
    }

    @GetMapping("/login")
    String login() {
        return "login";
    }

    @GetMapping("/admin")
    String admin(Authentication authentication, Model model) {
        List<Map<String, Object>> hosts = jdbc.queryForList(
            "SELECT hostname, username, status, maintenance_note FROM hosts ORDER BY id"
        );
        model.addAttribute("displayName",
            "kanderson".equals(authentication.getName()) ? "K. Anderson" : authentication.getName());
        model.addAttribute("managedHostCount", hosts.size());
        model.addAttribute("hosts", hosts);
        return "admin";
    }

    @GetMapping("/addhost")
    String addHostPage() {
        return "addhost";
    }

    @PostMapping("/addhost")
    String addHost(
        @RequestParam String hostname,
        @RequestParam String username,
        @RequestParam(defaultValue = "") String note,
        RedirectAttributes redirect
    ) {
        if (!HOST_PATTERN.matcher(hostname).matches()) {
            redirect.addFlashAttribute("errorMessage", "Invalid hostname!");
            return "redirect:/addhost";
        }
        if (username.isBlank() || username.chars().anyMatch(Character::isWhitespace)) {
            redirect.addFlashAttribute("errorMessage", "Invalid username!");
            return "redirect:/addhost";
        }
        jdbc.update(
            "INSERT INTO hosts (hostname, username, status, maintenance_note) VALUES (?, ?, 'Pending', ?)",
            hostname, username, note
        );
        redirect.addFlashAttribute("successMessage", "Host added to the maintenance inventory.");
        return "redirect:/admin";
    }

    @PostMapping("/executessh")
    String executeOverSsh(
        @RequestParam String host,
        @RequestParam String username,
        RedirectAttributes redirect
    ) throws IOException, InterruptedException {
        if (!HOST_PATTERN.matcher(host).matches()) {
            redirect.addFlashAttribute("errorMessage", "Invalid hostname!");
            return "redirect:/admin";
        }
        if (username.chars().anyMatch(Character::isWhitespace)) {
            redirect.addFlashAttribute("errorMessage", "Username can't contain whitespaces!");
            return "redirect:/admin";
        }

        // Faithful vulnerable boundary: host is filtered, username only rejects whitespace,
        // then both values are concatenated into a Bash command.
        String command = "/usr/bin/ssh -i /app/id_rsa " + username + "@" + host;
        Process process = new ProcessBuilder("/bin/bash", "-c", command)
            .redirectErrorStream(true)
            .start();

        boolean completed = process.waitFor(7, TimeUnit.SECONDS);
        if (!completed) {
            process.destroyForcibly();
            process.waitFor(2, TimeUnit.SECONDS);
        }
        String output = new String(process.getInputStream().readAllBytes(), StandardCharsets.UTF_8);
        boolean connected = completed && process.exitValue() == 0;
        redirect.addFlashAttribute("operationMessage",
            connected ? "The maintenance connection completed." : "SSH connection failed.");
        if (!output.isBlank()) {
            redirect.addFlashAttribute("operationDetail", output.lines().findFirst().orElse(""));
        }
        return "redirect:/admin";
    }
}

@Component
class SeededSessionKeeper implements ApplicationRunner {
    private final FindByIndexNameSessionRepository<Session> sessions;
    private final UserDetailsService users;
    private volatile String seededSessionId;

    SeededSessionKeeper(
        FindByIndexNameSessionRepository<Session> sessions,
        UserDetailsService users
    ) {
        this.sessions = sessions;
        this.users = users;
    }

    @Override
    public void run(ApplicationArguments args) {
        refreshSeededSession();
    }

    @Scheduled(fixedDelay = 60000)
    public void keepSessionAvailable() {
        refreshSeededSession();
    }

    private synchronized void refreshSeededSession() {
        Session session = seededSessionId == null ? null : sessions.findById(seededSessionId);
        if (session == null) {
            session = sessions.createSession();
            UserDetails principal = users.loadUserByUsername("kanderson");
            Authentication authentication = UsernamePasswordAuthenticationToken.authenticated(
                principal, null, principal.getAuthorities());
            SecurityContext context = SecurityContextHolder.createEmptyContext();
            context.setAuthentication(authentication);
            session.setAttribute(
                HttpSessionSecurityContextRepository.SPRING_SECURITY_CONTEXT_KEY, context);
            session.setAttribute(
                FindByIndexNameSessionRepository.PRINCIPAL_NAME_INDEX_NAME, "kanderson");
            session.setMaxInactiveInterval(Duration.ofMinutes(5));
            seededSessionId = session.getId();
        }
        session.setLastAccessedTime(Instant.now());
        sessions.save(session);
    }
}
