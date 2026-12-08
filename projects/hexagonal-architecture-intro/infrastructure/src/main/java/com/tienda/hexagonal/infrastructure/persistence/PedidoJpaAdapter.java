package com.tienda.hexagonal.infrastructure.persistence;

import com.tienda.hexagonal.infrastructure.entity.PedidoEntity;
import com.tienda.hexagonal.infrastructure.repository.PedidoRepository;
import model.PedidoModel;
import org.springframework.stereotype.Service;
import ports.out.PedidoPortOut;

import java.util.Date;
import java.util.List;
import java.util.Optional;

    @Service
public class PedidoJpaAdapter implements PedidoPortOut {
    private final PedidoRepository pedidoRepository;

    public PedidoJpaAdapter(PedidoRepository pedidoRepository) {
        this.pedidoRepository = pedidoRepository;
    }

    @Override
    public PedidoModel crearOut(PedidoModel pedidoModel) {
        PedidoEntity pedidoEntity = new PedidoEntity();
        pedidoEntity.setTotalSoles(pedidoModel.getTotalSoles());
        pedidoEntity.setEstadoPedido(pedidoModel.getEstadoPedido());

        pedidoRepository.save(pedidoEntity);
        pedidoModel.setId(pedidoEntity.getId());
        return pedidoModel;
    }

    @Override
    public Optional<PedidoModel> buscarPorIdOut(String id) {
        return Optional.empty();
    }

    @Override
    public List<PedidoModel> listarPedidosOut() {
        return List.of();
    }

    @Override
    public Optional<PedidoModel> cancelarPedidoOut(String id) {
        return Optional.empty();
    }

    @Override
    public Optional<PedidoModel> entregarPedidoOut(String id) {
        return Optional.empty();
    }

    @Override
    public Optional<PedidoModel> buscarPorNombreOut(String nombre) {
        return Optional.empty();
    }
}
