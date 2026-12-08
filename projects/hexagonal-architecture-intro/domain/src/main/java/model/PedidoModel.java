package model;

import java.util.Date;
import java.util.UUID;

public class PedidoModel {
    private UUID id;
    private int totalSoles;
    private EstadoPedido estadoPedido;
    private boolean rembolsado = false;
    private Date fechaCreacion = new Date();
    private Date fechaModificacion;

    public UUID getId() {
        return id;
    }

    public void setId(UUID id) {
        this.id = id;
    }

    public int getTotalSoles() {
        return totalSoles;
    }

    public void setTotalSoles(int totalSoles) {
        this.totalSoles = totalSoles;
    }

    public EstadoPedido getEstadoPedido() {
        return estadoPedido;
    }

    public void setEstadoPedido(EstadoPedido estadoPedido) {
        this.estadoPedido = estadoPedido;
    }

    public boolean isRembolsado() {
        return rembolsado;
    }

    public void setRembolsado(boolean rembolsado) {
        this.rembolsado = rembolsado;
    }

    public Date getFechaCreacion() {
        return fechaCreacion;
    }

    public void setFechaCreacion(Date fechaCreacion) {
        this.fechaCreacion = fechaCreacion;
    }

    public Date getFechaModificacion() {
        return fechaModificacion;
    }

    public void setFechaModificacion(Date fechaModificacion) {
        this.fechaModificacion = fechaModificacion;
    }
}
