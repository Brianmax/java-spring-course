package com.tienda.hexagonal.infrastructure.persistence;

import com.tienda.hexagonal.infrastructure.entity.PedidoEntity;
import com.tienda.hexagonal.infrastructure.repository.PedidoRepositoryMongo;
import model.PedidoModel;
import org.springframework.stereotype.Service;
import ports.out.PedidoPortOut;

import java.util.List;
import java.util.Optional;

    @Service
public class PedidoJpaAdapter implements PedidoPortOut {
//    private final PedidoRepository pedidoRepository;
    private final PedidoRepositoryMongo pedidoRepositoryMongo;

    public PedidoJpaAdapter(PedidoRepositoryMongo pedidoRepositoryMongo) {
//        this.pedidoRepository = pedidoRepository;
        this.pedidoRepositoryMongo = pedidoRepositoryMongo;
    }

    @Override
    public PedidoModel crearOut(PedidoModel pedidoModel) {
        PedidoEntity pedidoEntity = new PedidoEntity();
        pedidoEntity.setTotalSoles(pedidoModel.getTotalSoles());
        pedidoEntity.setEstadoPedido(pedidoModel.getEstadoPedido());

        pedidoRepositoryMongo.save(pedidoEntity);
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
