package com.tienda.hexagonal.infrastructure.controller;

import model.PedidoModel;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import ports.in.PedidoPortIn;
@RestController
@RequestMapping("/api/v1/pedido")
public class PedidoController {
    private PedidoPortIn pedidoPortIn;

    @PostMapping("/crear")
    public PedidoModel crearPedido(int totalSoles) {
        pedidoPortIn.crear(totalSoles);
    }
}
