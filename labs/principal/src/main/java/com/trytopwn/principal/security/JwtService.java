package com.trytopwn.principal.security;

import com.nimbusds.jose.EncryptionMethod;
import com.nimbusds.jose.JWEAlgorithm;
import com.nimbusds.jose.JWSAlgorithm;
import com.nimbusds.jose.jwk.JWKSet;
import com.nimbusds.jose.jwk.KeyUse;
import com.nimbusds.jose.jwk.RSAKey;
import org.pac4j.core.context.MockWebContext;
import org.pac4j.core.context.session.MockSessionStore;
import org.pac4j.core.credentials.TokenCredentials;
import org.pac4j.core.profile.UserProfile;
import org.pac4j.jwt.config.encryption.RSAEncryptionConfiguration;
import org.pac4j.jwt.config.signature.RSASignatureConfiguration;
import org.pac4j.jwt.credentials.authenticator.JwtAuthenticator;
import org.pac4j.jwt.profile.JwtGenerator;
import org.pac4j.core.profile.CommonProfile;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Component;
import org.springframework.web.server.ResponseStatusException;

import java.security.KeyPair;
import java.security.KeyPairGenerator;
import java.security.interfaces.RSAPublicKey;
import java.time.Instant;
import java.util.Date;
import java.util.List;
import java.util.Map;
import java.util.Set;

@Component
public class JwtService {
    public static final String ISSUER = "principal-platform";
    private static final String KEY_ID = "enc-key-1";
    private static final long TOKEN_TTL_SECONDS = 3600;
    private static final Set<String> ALLOWED_ROLES = Set.of("ROLE_USER", "ROLE_MANAGER", "ROLE_ADMIN");

    private final KeyPair keyPair;
    private final RSASignatureConfiguration signatureConfiguration;
    private final RSAEncryptionConfiguration encryptionConfiguration;
    private final JwtAuthenticator authenticator;
    private final String version = System.getenv().getOrDefault("PAC4J_VERSION", "6.0.3");

    public JwtService() {
        try {
            KeyPairGenerator generator = KeyPairGenerator.getInstance("RSA");
            generator.initialize(2048);
            this.keyPair = generator.generateKeyPair();
            this.signatureConfiguration = new RSASignatureConfiguration(keyPair, JWSAlgorithm.RS256);
            this.encryptionConfiguration = new RSAEncryptionConfiguration(
                keyPair, JWEAlgorithm.RSA_OAEP_256, EncryptionMethod.A128GCM
            );
            this.authenticator = new JwtAuthenticator();
            this.authenticator.addEncryptionConfiguration(encryptionConfiguration);
            // The original HTB PoC uses A256GCM although normal portal tokens
            // are issued with A128GCM. The target accepts both methods.
            this.authenticator.addEncryptionConfiguration(new RSAEncryptionConfiguration(
                keyPair, JWEAlgorithm.RSA_OAEP_256, EncryptionMethod.A256GCM
            ));
            this.authenticator.addSignatureConfiguration(signatureConfiguration);
        } catch (Exception e) {
            throw new IllegalStateException("Unable to initialize the platform token keys", e);
        }
    }

    public String version() {
        return version;
    }

    public String issueToken(String username, String role, String email) {
        CommonProfile profile = new CommonProfile();
        profile.setId(username);
        profile.addRole(role);
        profile.addAttribute("role", role);
        profile.addAttribute("iss", ISSUER);
        profile.addAttribute("email", email);

        JwtGenerator tokenGenerator = new JwtGenerator(signatureConfiguration, encryptionConfiguration);
        tokenGenerator.setExpirationTime(Date.from(Instant.now().plusSeconds(TOKEN_TTL_SECONDS)));
        return tokenGenerator.generate(profile);
    }

    public AuthenticatedUser authenticate(String token) {
        if (token == null || token.isBlank()) {
            throw new ResponseStatusException(HttpStatus.UNAUTHORIZED, "Authentication required");
        }
        try {
            TokenCredentials credentials = new TokenCredentials(token);
            authenticator.validate(credentials, MockWebContext.create(), new MockSessionStore());
            UserProfile profile = credentials.getUserProfile();
            if (profile == null) {
                throw new ResponseStatusException(HttpStatus.UNAUTHORIZED, "Invalid bearer token");
            }
            String username = profile.getId();
            Object issuer = profile.getAttribute("iss");
            Object roleValue = profile.getAttribute("role");
            String role = roleValue == null ? "" : roleValue.toString();
            if (username == null || username.isBlank()
                || !ISSUER.equals(issuer)
                || !ALLOWED_ROLES.contains(role)) {
                throw new ResponseStatusException(HttpStatus.UNAUTHORIZED, "Invalid bearer token claims");
            }
            return new AuthenticatedUser(username, role);
        } catch (ResponseStatusException e) {
            throw e;
        } catch (Exception e) {
            throw new ResponseStatusException(HttpStatus.UNAUTHORIZED, "Invalid bearer token", e);
        }
    }

    public Map<String, Object> publicJwks() {
        RSAKey publicKey = new RSAKey.Builder((RSAPublicKey) keyPair.getPublic())
            .keyID(KEY_ID)
            .algorithm(JWEAlgorithm.RSA_OAEP_256)
            .keyUse(KeyUse.ENCRYPTION)
            .build()
            .toPublicJWK();
        return new JWKSet(publicKey).toJSONObject();
    }
}
