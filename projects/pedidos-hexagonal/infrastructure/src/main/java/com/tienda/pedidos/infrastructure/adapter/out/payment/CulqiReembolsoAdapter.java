package com.tienda.pedidos.infrastructure.adapter.out.payment;

import com.tienda.pedidos.application.port.out.ProcesarReembolsoPort;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * Adaptador alternativo simulado de pasarela Culqi, disponible para seleccionar en PedidoConfig.
 */
public class CulqiReembolsoAdapter implements ProcesarReembolsoPort {

    private static final Logger log = LoggerFactory.getLogger(CulqiReembolsoAdapter.class);

    @Override
    public void reembolsar(String pedidoId, int montoSoles) {
        log.info("[CULQI] Reembolso simulado aprobado para pedido {} por S/ {}", pedidoId, montoSoles);
    }
}
