package com.tienda.pedidos.application.port.in;

import com.tienda.pedidos.domain.model.Pedido;

import java.time.Instant;
import java.util.List;
import java.util.Optional;

/**
 * Puerto de entrada único: operaciones disponibles para los adaptadores de entrada.
 */
public interface PedidosUseCases {

    Pedido crear(String id, int totalSoles);

    Optional<Pedido> buscarPorId(String id);

    List<Pedido> listarTodos();

    Optional<Pedido> cancelar(String id);

    Optional<Pedido> entregar(String id);

    int expirarAnterioresA(Instant fechaLimite);
}
