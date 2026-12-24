import java.util.Locale;

public class StockInsuficienteException extends NegocioException {
    private final String producto;
    private final int disponible;
    private final int solicitado;

    // TODO 1: Inicializar codigoError="STOCK_INSUFICIENTE", guardar producto/disponible/solicitado
    // y completar el mensaje descriptivo y los getters.
    public StockInsuficienteException(String producto, int disponible, int solicitado) {
        super("STOCK_INSUFICIENTE", String.format(Locale.US, "Stock insuficiente para %s: disponible=%d, solicitado=%d.", producto, disponible, solicitado));
        this.producto = producto;
        this.disponible = disponible;
        this.solicitado = solicitado;
    }

    public String getProducto() {
        return producto;
    }

    public int getDisponible() {
        return disponible;
    }

    public int getSolicitado() {
        return solicitado;
    }
}
