package htb.cloudhosting;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.time.Instant;
import java.util.LinkedHashMap;
import java.util.Locale;
import java.util.Map;
import java.util.regex.Pattern;

import jakarta.servlet.http.Cookie;

import org.springframework.boot.ApplicationArguments;
import org.springframework.boot.ApplicationRunner;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.actuate.endpoint.annotation.Endpoint;
import org.springframework.boot.actuate.endpoint.annotation.ReadOperation;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.scheduling.annotation.EnableScheduling;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.security.authentication.AuthenticationProvider;
import org.springframework.security.authentication.dao.DaoAuthenticationProvider;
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
import org.springframework.security.web.authentication.HttpStatusEntryPoint;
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
import org.springframework.web.servlet.config.annotation.ViewControllerRegistry;
import org.springframework.web.servlet.config.annotation.WebMvcConfigurer;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;

@SpringBootApplication(excludeName = "org.springframework.boot.actuate.autoconfigure.session.SessionsEndpointAutoConfiguration")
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
    UserDetailsService userDetailsService(org.springframework.jdbc.core.JdbcTemplate jdbc) {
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
    AuthenticationProvider authenticationProvider(
        UserDetailsService users,
        PasswordEncoder passwordEncoder
    ) {
        DaoAuthenticationProvider provider = new DaoAuthenticationProvider();
        provider.setUserDetailsService(users);
        provider.setPasswordEncoder(passwordEncoder);
        return provider;
    }

    @Bean
    SecurityFilterChain securityFilterChain(HttpSecurity http) throws Exception {
        http.authorizeHttpRequests(auth -> auth
                .requestMatchers("/", "/index", "/login", "/logout", "/css/**",
                    "/webjars/**", "/actuator/**", "/error", "/favicon.ico").permitAll()
                .requestMatchers("/admin", "/executessh").authenticated()
                .anyRequest().permitAll())
            .exceptionHandling(ex -> ex.authenticationEntryPoint(
                new HttpStatusEntryPoint(HttpStatus.UNAUTHORIZED)))
            .formLogin(form -> form
                .loginPage("/login")
                .defaultSuccessUrl("/admin", true)
                .failureUrl("/login?error")
                .permitAll())
            .rememberMe(remember -> remember
                .key("cozyhosting-remember-me-key")
                .rememberMeParameter("remember")
                .tokenValiditySeconds(1209600))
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
        serializer.setUseBase64Encoding(false);
        serializer.setUseHttpOnlyCookie(true);
        return serializer;
    }
}

@Controller
class CozySiteController {
    private static final Pattern HOST_PATTERN =
        Pattern.compile("[A-Za-z0-9][A-Za-z0-9.-]{0,252}");

    private final org.springframework.jdbc.core.JdbcTemplate jdbc;

    CozySiteController(org.springframework.jdbc.core.JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    @GetMapping({"/", "/index"})
    public String index() {
        return "index";
    }

    @GetMapping("/login")
    public String login() {
        return "login";
    }

    @GetMapping("/logout")
    public ResponseEntity<Void> logout(
        jakarta.servlet.http.HttpServletRequest request,
        jakarta.servlet.http.HttpServletResponse response
    ) {
        jakarta.servlet.http.HttpSession session = request.getSession(false);
        if (session != null) {
            session.invalidate();
        }
        SecurityContextHolder.clearContext();
        for (String cookieName : new String[] {"JSESSIONID", "remember-me"}) {
            Cookie cookie = new Cookie(cookieName, "");
            cookie.setPath("/");
            cookie.setMaxAge(0);
            cookie.setHttpOnly(true);
            response.addCookie(cookie);
        }
        return ResponseEntity.noContent().build();
    }

    @GetMapping("/admin")
    public String admin(Authentication authentication, Model model) {
        String maintenanceNote = jdbc.queryForObject(
            "SELECT maintenance_note FROM hosts WHERE hostname = ? AND username = ?",
            String.class,
            "localhost",
            "kanderson"
        );
        model.addAttribute("displayName",
            "kanderson".equals(authentication.getName()) ? "K. Anderson" : authentication.getName());
        model.addAttribute("maintenanceNote", maintenanceNote);
        return "admin";
    }

    @PostMapping("/executessh")
    public String executeOverSsh(
        @RequestParam("host") String host,
        @RequestParam("username") String username,
        RedirectAttributes redirect
    ) throws IOException, InterruptedException {
        if (!HOST_PATTERN.matcher(host).matches()) {
            redirect.addAttribute("error", "Invalid hostname!");
            return "redirect:/admin";
        }
        if (username.chars().anyMatch(Character::isWhitespace)) {
            redirect.addAttribute("error", "Username can't contain whitespaces!");
            return "redirect:/admin";
        }

        // Intentional source-faithful vulnerability: the username is only checked
        // for whitespace, then concatenated into a Bash command without shell escaping.
        String command = "/usr/bin/ssh -i /app/id_rsa " + username + "@" + host;
        Process process = new ProcessBuilder("/bin/bash", "-c", command)
            .redirectErrorStream(true)
            .start();

        // A real interactive connection keeps the request open, as in the original app.
        String output = new String(process.getInputStream().readAllBytes(), StandardCharsets.UTF_8);
        process.waitFor();
        redirect.addAttribute("error", output.isBlank() ? "SSH connection failed." : output.trim());
        return "redirect:/admin";
    }

}

@Configuration
class CozyViewConfiguration implements WebMvcConfigurer {
    @Override
    public void addViewControllers(ViewControllerRegistry registry) {
        registry.addViewController("/addhost").setViewName("addhost");
    }
}

@Component
@Endpoint(id = "sessions")
class CozySessionsEndpoint {
    private final org.springframework.jdbc.core.JdbcTemplate jdbc;

    CozySessionsEndpoint(org.springframework.jdbc.core.JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    @ReadOperation
    public Map<String, String> sessions() {
        Map<String, String> result = new LinkedHashMap<>();
        jdbc.query(
            "SELECT SESSION_ID, PRINCIPAL_NAME FROM SPRING_SESSION WHERE EXPIRY_TIME > ? ORDER BY LAST_ACCESS_TIME DESC",
            statement -> statement.setLong(1, System.currentTimeMillis()),
            row -> {
                String sessionId = row.getString("SESSION_ID").trim();
                String principal = row.getString("PRINCIPAL_NAME");
                result.put(sessionId, principal == null ? "UNAUTHORIZED" : principal);
            }
        );
        return result;
    }
}

@Component
class SeededSessionKeeper implements ApplicationRunner {
    private final FindByIndexNameSessionRepository sessions;
    private final UserDetailsService users;
    private volatile String seededSessionId;

    SeededSessionKeeper(
        FindByIndexNameSessionRepository sessions,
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
