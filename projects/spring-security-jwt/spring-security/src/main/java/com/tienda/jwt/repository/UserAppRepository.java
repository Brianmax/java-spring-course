package com.tienda.jwt.repository;

import com.tienda.jwt.entities.UserApp;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.Optional;
import java.util.UUID;

public interface UserAppRepository extends JpaRepository<UserApp, UUID> {
    Optional<UserApp> findByUsername(String username);
}
