package com.tienda.hexagonal.infrastructure.entity;

import jakarta.persistence.Entity;
import jakarta.persistence.Table;
import model.EstadoPedido;

import java.util.Date;

@Entity
@Table
public class PedidoEntity {
    private String id;
    private int totalSoles;
    private EstadoPedido estadoPedido;
    private boolean rembolsado;
    private Date fechaCreacion;
}
