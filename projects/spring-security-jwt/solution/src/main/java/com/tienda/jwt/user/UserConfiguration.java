package com.tienda.jwt.user;

import java.util.Collections;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.CommandLineRunner;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.security.core.userdetails.User;
import org.springframework.security.core.userdetails.UserDetailsService;
import org.springframework.security.core.userdetails.UsernameNotFoundException;
import org.springframework.security.crypto.password.PasswordEncoder;

@Configuration
public class UserConfiguration {
    @Bean
    UserDetailsService userDetailsService(AppUserRepository users) {
        return username -> users.findById(username)
                .map(user -> User.withUsername(user.getUsername())
                        .password(user.getPasswordHash())
                        .authorities(Collections.emptyList())
                        .build())
                .orElseThrow(() -> new UsernameNotFoundException("User not found"));
    }

    @Bean
    CommandLineRunner seedUser(AppUserRepository users, PasswordEncoder encoder,
                               @Value("${app.demo.username}") String username,
                               @Value("${app.demo.password}") String password) {
        return args -> {
            if (password == null || password.isBlank()) {
                throw new IllegalStateException("DEMO_PASSWORD must be configured");
            }

            users.findById(username)
                    .orElseGet(() -> users.save(new AppUser(username, encoder.encode(password))));
        };
    }
}
