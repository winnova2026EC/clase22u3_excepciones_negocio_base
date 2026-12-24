import java.util.Locale;

public class ValidadorPedido {
    // TODO 2: Aplicar validaciones defensivas y lanzar las excepciones correspondientes:
    // - producto nulo o vacio -> DatosPedidoInvalidosException("producto", ...)
    // - cantidad <= 0 -> DatosPedidoInvalidosException("cantidad", ...)
    // - precioUnitario <= 0 -> DatosPedidoInvalidosException("precioUnitario", ...)
    // - cantidad > stockDisponible -> StockInsuficienteException(producto, stockDisponible, cantidad)
    // Si todo es valido, devolver el resumen con el total formateado (Locale.US).
    public String confirmar(String producto, int cantidad, double precioUnitario, int stockDisponible)
            throws NegocioException {
        if (producto == null || producto.trim().isEmpty()) {
            throw new DatosPedidoInvalidosException("producto", "El producto no puede ser nulo ni estar vacio.");
        }
        if (cantidad <= 0) {
            throw new DatosPedidoInvalidosException("cantidad", "La cantidad debe ser mayor que cero.");
        }
        if (precioUnitario <= 0) {
            throw new DatosPedidoInvalidosException("precioUnitario", "El precio unitario debe ser mayor que cero.");
        }
        if (cantidad > stockDisponible) {
            throw new StockInsuficienteException(producto, stockDisponible, cantidad);
        }
        double total = cantidad * precioUnitario;
        return String.format(Locale.US, "Pedido confirmado: %s x%d | Total=%.2f", producto, cantidad, total);
    }
}
