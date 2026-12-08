package com.tienda.hexagonal.infrastructure.entity;

import jakarta.persistence.*;
import lombok.Getter;
import lombok.Setter;
import model.EstadoPedido;

import java.util.Date;
import java.util.UUID;

@Entity
@Table(name = "pedido")
@Getter
@Setter
public class PedidoEntity {
    @Id
    @GeneratedValue(strategy = GenerationType.UUID)
    private UUID id;

    @Column(name = "total_soles")
    private int totalSoles;

    @Column(name = "estado_pedio")
    private EstadoPedido estadoPedido;

    private boolean rembolsado = false;

    @Column(name = "fecha_creacion")
    private Date fechaCreacion = new Date();

    @Column(name = "fecha_modificacion")
    private Date fechaModificacion;
}
