package com.tienda.hexagonal.infrastructure.entity;

import jakarta.persistence.*;
import lombok.Getter;
import lombok.Setter;
import model.EstadoPedido;
import org.springframework.data.annotation.Id;
import org.springframework.data.mongodb.core.mapping.Document;

import java.util.Date;
import java.util.UUID;

//@Entity
//@Table(name = "pedido")
@Getter
@Setter
@Document(collection = "pedidos")
public class PedidoEntity {
//    @Id
//    @GeneratedValue(strategy = GenerationType.UUID)
    @Id
    private UUID id = UUID.randomUUID();

//    @Column(name = "total_soles")
    private int totalSoles;

//    @Column(name = "estado_pedio")
    private EstadoPedido estadoPedido;

    private boolean rembolsado = false;

//    @Column(name = "fecha_creacion")
    private Date fechaCreacion = new Date();

//    @Column(name = "fecha_modificacion")
    private Date fechaModificacion;
}
