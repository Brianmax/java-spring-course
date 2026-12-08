package ports.out;

import model.PedidoModel;

import java.util.List;
import java.util.Optional;

public interface PedidoPortOut {
    PedidoModel crearOut(PedidoModel pedidoModel);
    Optional<PedidoModel> buscarPorIdOut(String id);
    List<PedidoModel> listarPedidosOut();
    Optional<PedidoModel> cancelarPedidoOut(String id);
    Optional<PedidoModel> entregarPedidoOut(String id);
    Optional<PedidoModel> buscarPorNombreOut(String nombre);
}
