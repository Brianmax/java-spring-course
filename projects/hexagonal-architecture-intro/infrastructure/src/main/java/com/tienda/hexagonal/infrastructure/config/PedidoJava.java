package com.tienda.hexagonal.infrastructure.config;

import impl.PedidoPortInImpl;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import ports.in.PedidoPortIn;

@Configuration
public class PedidoJava {

    @Bean
    public PedidoPortIn pedidoPortIn() {
        return new PedidoPortInImpl();
    }
}
