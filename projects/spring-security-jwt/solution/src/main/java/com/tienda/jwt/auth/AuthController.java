package com.tienda.jwt.auth;

import java.time.Instant;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.security.authentication.AuthenticationManager;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.AuthenticationException;
import org.springframework.security.oauth2.jose.jws.MacAlgorithm;
import org.springframework.security.oauth2.jwt.JwsHeader;
import org.springframework.security.oauth2.jwt.JwtClaimsSet;
import org.springframework.security.oauth2.jwt.JwtEncoder;
import org.springframework.security.oauth2.jwt.JwtEncoderParameters;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/auth")
public class AuthController {
    private final AuthenticationManager authenticationManager;
    private final JwtEncoder encoder;
    private final String issuer;
    private final long lifetime;

    public AuthController(AuthenticationManager authenticationManager, JwtEncoder encoder,
                          @Value("${app.jwt.issuer}") String issuer,
                          @Value("${app.jwt.lifetime-seconds:900}") long lifetime) {
        this.authenticationManager = authenticationManager;
        this.encoder = encoder;
        this.issuer = issuer;
        this.lifetime = lifetime;
    }

    @PostMapping("/login")
    LoginResponse login(@RequestBody LoginRequest request) {
        if (request == null
                || request.username() == null
                || request.username().isBlank()
                || request.password() == null
                || request.password().isBlank()) {
            throw new InvalidLoginRequest();
        }

        try {
            var authentication = authenticationManager.authenticate(
                    new UsernamePasswordAuthenticationToken(request.username(), request.password()));
            Instant now = Instant.now();
            var claims = JwtClaimsSet.builder()
                    .issuer(issuer)
                    .subject(authentication.getName())
                    .issuedAt(now)
                    .expiresAt(now.plusSeconds(lifetime))
                    .build();
            var header = JwsHeader.with(MacAlgorithm.HS256).build();
            var token = encoder.encode(JwtEncoderParameters.from(header, claims)).getTokenValue();
            return new LoginResponse(token, "Bearer", lifetime);
        } catch (AuthenticationException ex) {
            throw new InvalidCredentials();
        }
    }

    record LoginRequest(String username, String password) {
    }

    record LoginResponse(String accessToken, String tokenType, long expiresIn) {
    }

    static class InvalidLoginRequest extends RuntimeException {
    }

    static class InvalidCredentials extends RuntimeException {
    }
}
