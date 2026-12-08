package ports.in;

import model.PedidoModel;

import javax.swing.text.html.Option;
import java.util.List;
import java.util.Optional;

public interface PedidoPortIn {
    PedidoModel crear(int totalSoles);
    Optional<PedidoModel> buscarPorId(String id);
    List<PedidoModel> listarPedidos();
    Optional<PedidoModel> cancelarPedido(String id);
    Optional<PedidoModel> entregarPedido(String id);
    Optional<PedidoModel> buscarPorNombre(String nombre);
}
