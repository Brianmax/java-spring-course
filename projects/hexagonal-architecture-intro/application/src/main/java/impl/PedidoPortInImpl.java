package impl;

import model.PedidoModel;
import ports.in.PedidoPortIn;

import java.util.List;
import java.util.Optional;

public class PedidoPortInImpl implements PedidoPortIn {
    @Override
    public PedidoModel crear(int totalSoles) {
        // pedido debe ser mayor que 0
        // pedido maxiomo 5000
        // si el peido es mayor que 2000 entonces aplicamos envio gratis
        // llamar al puerto de salida enviando la informacion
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
