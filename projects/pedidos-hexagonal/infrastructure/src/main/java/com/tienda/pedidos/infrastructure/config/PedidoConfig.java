package com.tienda.pedidos.infrastructure.config;

import com.tienda.pedidos.application.port.in.PedidosUseCases;
import com.tienda.pedidos.application.port.out.NotificarEventoPedidoPort;
import com.tienda.pedidos.application.port.out.PedidoRepositoryPort;
import com.tienda.pedidos.application.port.out.ProcesarReembolsoPort;
import com.tienda.pedidos.application.service.PedidoUseCaseService;
import com.tienda.pedidos.domain.model.EstadoPedido;
import com.tienda.pedidos.domain.model.Pedido;
import com.tienda.pedidos.infrastructure.adapter.out.payment.StripeReembolsoAdapter;
import org.springframework.boot.CommandLineRunner;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

import java.time.Clock;
import java.time.Instant;

/**
 * Ensamblaje Spring Boot: conecta el núcleo Java puro con PostgreSQL y los adaptadores de salida.
 */
@Configuration
public class PedidoConfig {

    @Bean
    public Clock systemClock() {
        return Clock.systemUTC();
    }

    @Bean
    public ProcesarReembolsoPort procesarReembolsoPort() {
        return new StripeReembolsoAdapter();
    }

    @Bean
    public PedidosUseCases pedidoUseCaseService(
            PedidoRepositoryPort pedidoRepositoryPort,
            NotificarEventoPedidoPort notificarEventoPedidoPort,
            ProcesarReembolsoPort procesarReembolsoPort,
            Clock systemClock
    ) {
        return new PedidoUseCaseService(
                pedidoRepositoryPort,
                notificarEventoPedidoPort,
                procesarReembolsoPort,
                systemClock
        );
    }

    @Bean
    public CommandLineRunner seedDemoPedidos(PedidoRepositoryPort pedidos, Clock clock) {
        return args -> {
            Instant ahora = Instant.now(clock);
            if (!pedidos.existePorId("ORD-101")) {
                pedidos.guardar(Pedido.crear("ORD-101", 120, ahora));
            }
            if (!pedidos.existePorId("ORD-102")) {
                pedidos.guardar(Pedido.reconstituir("ORD-102", 85, EstadoPedido.ENTREGADO, ahora, false));
            }
        };
    }
}
