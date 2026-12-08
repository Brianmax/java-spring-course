package impl;

import model.PedidoModel;
import ports.in.PedidoPortIn;

import java.util.List;
import java.util.Optional;
public class PedidoPortInImpl implements PedidoPortIn {
    @Override
    public PedidoModel crear(int totalSoles) {
        if(totalSoles > 0) {
            throw new ArithmeticException("Numero no valido");
        }
        PedidoModel pedidoModel = new PedidoModel();

        return null;
    }

    @Override
    public Optional<PedidoModel> buscarPorId(String id) {
        return Optional.empty();
    }

    @Override
    public List<PedidoModel> listarPedidos() {
        return List.of();
    }

    @Override
    public Optional<PedidoModel> cancelarPedido(String id) {
        return Optional.empty();
    }

    @Override
    public Optional<PedidoModel> entregarPedido(String id) {
        return Optional.empty();
    }

    @Override
    public Optional<PedidoModel> buscarPorNombre(String nombre) {
        return Optional.empty();
    }
}
