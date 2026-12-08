package model;

import java.util.Date;
import java.util.UUID;

public class PedidoModel {
    private UUID id;
    private int totalSoles;
    private EstadoPedido estadoPedido;
    private boolean rembolsado;
    private Date fechaCreacion;
    private Date fechaModificacion;
}
