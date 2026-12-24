---
name: excepciones-negocio-java
description: Orienta la implementación de excepciones de negocio en proyectos Java, incluyendo excepciones personalizadas, validaciones defensivas, propagación entre capas y manejo centralizado de errores.
---

# excepciones-negocio-java

Skill que establece buenas prácticas para diseñar e implementar excepciones de negocio en proyectos Java, manteniendo consistencia con la arquitectura del dominio y un manejo claro y centralizado de errores.

## Cuándo utilizar esta Skill

Utiliza esta Skill en los siguientes escenarios:

- Al crear excepciones personalizadas del dominio.
- Al validar datos de entrada en métodos o servicios.
- Al aplicar reglas de negocio.
- Al propagar excepciones entre capas.
- Al centralizar el manejo de errores en un controlador o punto de entrada.

## Convenciones para excepciones

- Crear excepciones específicas del dominio en lugar de reutilizar excepciones genéricas.
- Utilizar códigos de error descriptivos mediante el atributo `codigoError` (por ejemplo, `"STOCK_INSUFICIENTE"`).
- Conservar mensajes claros, concisos y útiles para diagnosticar el problema.
- Utilizar constructores que inicialicen todos los datos relevantes y exponer *getters* cuando sean necesarios para consultar el contexto del error.

## Validaciones defensivas

- Validar los datos de entrada al inicio del método, antes de ejecutar la lógica principal o cálculos.
- Rechazar valores `null`, cadenas vacías o con solo espacios, y valores numéricos fuera de los límites permitidos.
- Diferenciar claramente los datos de entrada inválidos (por ejemplo, `DatosPedidoInvalidosException`) de las reglas de negocio incumplidas (por ejemplo, `StockInsuficienteException`).
- Lanzar siempre la excepción específica que corresponda al error detectado.

## Propagación de excepciones

- Utilizar `throw` para lanzar la instancia de la excepción cuando ocurre una condición inválida o se incumple una regla de negocio.
- Utilizar `throws` en la firma del método para declarar la propagación de excepciones verificadas (*checked*).
- No ocultar errores ni reemplazar excepciones específicas por excepciones genéricas.

## Manejo centralizado

- Utilizar bloques `try-catch` en el componente responsable de gestionar errores (por ejemplo, `ControladorErroresCentral`).
- Capturar primero las excepciones más específicas y después las clases padre (por ejemplo, `StockInsuficienteException` antes de `NegocioException`).
- Devolver mensajes y códigos de error comprensibles y consistentes.
- No exponer trazas internas (*stack traces*) al usuario final.

## Prácticas prohibidas

- No utilizar bloques `catch` vacíos.
- No utilizar `throw new Exception("...")` para representar errores de dominio.
- No capturar `Throwable` o `Error` indiscriminadamente.
- No ignorar excepciones.
- No duplicar innecesariamente el manejo de errores en distintas capas.

## Ejemplo práctico

```java
import java.util.Locale;

public class StockInsuficienteException extends NegocioException {
    private final String producto;
    private final int disponible;
    private final int solicitado;

    public StockInsuficienteException(String producto, int disponible, int solicitado) {
        super("STOCK_INSUFICIENTE", String.format(
                Locale.US,
                "Stock insuficiente para %s: disponible=%d, solicitado=%d.",
                producto, disponible, solicitado));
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
```

## Lista de comprobación

Antes de considerar terminada una implementación de excepciones de negocio en Java, verifica:

- [ ] Las excepciones creadas representan errores específicos del dominio.
- [ ] Las excepciones de negocio incluyen un `codigoError` descriptivo y un mensaje claro.
- [ ] Los atributos y *getters* necesarios están definidos correctamente.
- [ ] Las validaciones defensivas se ejecutan al inicio del método y diferencian datos inválidos de reglas de negocio.
- [ ] Se utiliza `throw` y `throws` correctamente sin ocultar excepciones específicas.
- [ ] El manejo `try-catch` está centralizado en el componente correspondiente y ordenado de lo más específico a lo más general.
- [ ] No existen bloques `catch` vacíos, capturas de `Throwable`/`Error` ni trazas internas expuestas al usuario final.
- [ ] El proyecto compila sin errores y los casos de prueba producen las salidas esperadas.
