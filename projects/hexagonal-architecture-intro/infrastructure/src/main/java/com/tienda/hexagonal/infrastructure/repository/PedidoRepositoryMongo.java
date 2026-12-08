package com.tienda.hexagonal.infrastructure.repository;

import com.tienda.hexagonal.infrastructure.entity.PedidoEntity;
import org.springframework.data.mongodb.repository.MongoRepository;

import java.util.UUID;

public interface PedidoRepositoryMongo extends MongoRepository<PedidoEntity, UUID> {
}
