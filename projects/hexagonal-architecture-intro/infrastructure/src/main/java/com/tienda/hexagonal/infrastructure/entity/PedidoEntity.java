package com.tienda.hexagonal.infrastructure.entity;

import jakarta.persistence.*;
import model.EstadoPedido;

import java.util.Date;
import java.util.UUID;

@Entity
@Table
public class PedidoEntity {
    @Id
    @GeneratedValue(strategy = GenerationType.UUID)
    private UUID id;

    @Column(name = "total_soles")
    private int totalSoles;

    @Column(name = "estado_pedio")
    private EstadoPedido estadoPedido;

    private boolean rembolsado;

    @Column(name = "fecha_creacion")
    private Date fechaCreacion;

    @Column(name = "fecha_modificacion")
    private Date fechaModificacion;
}
