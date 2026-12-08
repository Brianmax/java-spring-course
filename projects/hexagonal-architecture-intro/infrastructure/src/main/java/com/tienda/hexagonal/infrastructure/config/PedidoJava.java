package com.tienda.hexagonal.infrastructure.config;

import com.tienda.hexagonal.infrastructure.persistence.PedidoJpaAdapter;
import impl.PedidoPortInImpl;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import ports.in.PedidoPortIn;
import ports.out.PedidoPortOut;

@Configuration
public class PedidoJava {

    @Bean
    public PedidoPortIn pedidoPortIn(PedidoPortOut pedidoPortOut) {
        return new PedidoPortInImpl(pedidoPortOut);
    }
}
