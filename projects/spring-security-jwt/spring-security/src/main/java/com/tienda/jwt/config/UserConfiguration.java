package com.tienda.jwt.config;

import com.tienda.jwt.entities.Role;
import com.tienda.jwt.entities.UserApp;
import com.tienda.jwt.repository.RoleRepository;
import com.tienda.jwt.repository.UserAppRepository;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.CommandLineRunner;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.security.crypto.password.PasswordEncoder;


@Configuration
public class UserConfiguration {
    @Bean
    CommandLineRunner seedUser(UserAppRepository users,
                               PasswordEncoder encoder,
                               RoleRepository roleRepository,
                               @Value("${app.demo.username}") String adminUsername,
                               @Value("${app.demo.password}") String adminPassword,
                               @Value("${app.demo.user.username}") String username,
                               @Value("${app.demo.user.password}") String password
    ) {
        return args -> {
            if (password == null || password.isBlank()) {
                throw new IllegalStateException("DEMO_PASSWORD must be configured");
            }

            Role roleUser = roleRepository.findByName("USER").orElse(null);
            Role roleAdmin = roleRepository.findByName("ADMIN").orElse(null);

            // Usuario normal
            users.findByUsername(username)
                    .orElseGet(() -> users.save(new UserApp(username, encoder.encode(password), roleUser)));

            // Usuario admin
            users.findByUsername(adminUsername)
                    .orElseGet(() -> users.save(new UserApp(adminUsername, encoder.encode(adminPassword), roleAdmin)));
        };
    }
}
