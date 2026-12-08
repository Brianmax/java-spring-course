package com.tienda.hexagonal.infrastructure.controller;

import model.PedidoModel;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.data.repository.query.Param;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import ports.in.PedidoPortIn;
@RestController
@RequestMapping("/api/v1/pedido")
public class PedidoController {
    private final PedidoPortIn pedidoPortIn;

    public PedidoController(PedidoPortIn pedidoPortIn) {
        this.pedidoPortIn = pedidoPortIn;
    }


    @PostMapping("/crear")
    public PedidoModel crearPedido(@RequestParam int totalSoles) {
        return pedidoPortIn.crear(totalSoles);
    }
}
