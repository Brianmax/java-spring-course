package com.tienda.hexagonal.infrastructure.repository;

import com.tienda.hexagonal.infrastructure.entity.PedidoEntity;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.UUID;

public interface PedidoRepository extends JpaRepository<PedidoEntity, UUID> {
}
