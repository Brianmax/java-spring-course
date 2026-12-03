# Estructura de archivos de `pedidos-hexagonal`

Árbol del código fuente, las pruebas y la configuración del proyecto. Las rutas de carpetas sin bifurcaciones se muestran juntas para facilitar la lectura.

Se omiten `target/` (archivos de compilación), `.idea/` (configuración local de IntelliJ IDEA) y los recursos del sitio web (`index.html`, `project-data.js` y `pedidos-hexagonal.zip`).

```text
pedidos-hexagonal/
├── .mvn/
│   └── wrapper/
│       └── maven-wrapper.properties
├── application/
│   ├── src/
│   │   ├── main/java/com/tienda/pedidos/application/
│   │   │   ├── port/
│   │   │   │   ├── in/
│   │   │   │   │   └── PedidosUseCases.java
│   │   │   │   └── out/
│   │   │   │       ├── NotificarEventoPedidoPort.java
│   │   │   │       ├── PedidoRepositoryPort.java
│   │   │   │       └── ProcesarReembolsoPort.java
│   │   │   └── service/
│   │   │       └── PedidoUseCaseService.java
│   │   └── test/java/com/tienda/pedidos/application/
│   │       ├── fake/
│   │       │   ├── NotificadorEnMemoria.java
│   │       │   ├── ReembolsoEnMemoria.java
│   │       │   └── RepositorioPedidosEnMemoria.java
│   │       └── service/
│   │           └── PedidoUseCaseServiceTest.java
│   └── pom.xml
├── domain/
│   ├── src/
│   │   ├── main/java/com/tienda/pedidos/domain/
│   │   │   ├── exception/
│   │   │   │   ├── PedidoDuplicadoException.java
│   │   │   │   ├── PedidoEstadoInvalidoException.java
│   │   │   │   ├── PedidoInvalidoException.java
│   │   │   │   └── PedidoNoCancelableException.java
│   │   │   └── model/
│   │   │       ├── EstadoPedido.java
│   │   │       └── Pedido.java
│   │   └── test/java/com/tienda/pedidos/domain/model/
│   │       └── PedidoTest.java
│   └── pom.xml
├── infrastructure/
│   ├── src/
│   │   ├── main/
│   │   │   ├── java/com/tienda/pedidos/infrastructure/
│   │   │   │   ├── adapter/
│   │   │   │   │   ├── in/
│   │   │   │   │   │   ├── scheduler/
│   │   │   │   │   │   │   └── PedidosExpiradosJob.java
│   │   │   │   │   │   └── web/
│   │   │   │   │   │       ├── CrearPedidoRequest.java
│   │   │   │   │   │       ├── ErrorResponse.java
│   │   │   │   │   │       ├── PedidoController.java
│   │   │   │   │   │       ├── PedidoExceptionHandler.java
│   │   │   │   │   │       └── PedidoResponse.java
│   │   │   │   │   └── out/
│   │   │   │   │       ├── messaging/
│   │   │   │   │       │   └── LogEventoPedidoAdapter.java
│   │   │   │   │       ├── payment/
│   │   │   │   │       │   ├── CulqiReembolsoAdapter.java
│   │   │   │   │       │   └── StripeReembolsoAdapter.java
│   │   │   │   │       └── persistence/jpa/
│   │   │   │   │           ├── PedidoEntity.java
│   │   │   │   │           ├── PedidoJpaAdapter.java
│   │   │   │   │           ├── PedidoMapper.java
│   │   │   │   │           └── SpringDataPedidoRepository.java
│   │   │   │   ├── config/
│   │   │   │   │   └── PedidoConfig.java
│   │   │   │   └── PedidosHexagonalApplication.java
│   │   │   └── resources/
│   │   │       └── application.properties
│   │   └── test/java/com/tienda/pedidos/infrastructure/adapter/
│   │       ├── in/web/
│   │       │   └── PedidoControllerIntegrationTest.java
│   │       └── out/persistence/jpa/
│   │           └── PedidoMapperTest.java
│   └── pom.xml
├── scripts/
│   └── check_api.sh
├── .gitignore
├── GUIDE.md
├── README.md
├── STRUCTURE.md
├── mvnw
├── mvnw.cmd
└── pom.xml
```

## Qué contiene cada parte

- **`domain/`**: modelo del pedido, estados y reglas de negocio, sin Spring ni JPA.
- **`application/`**: casos de uso y puertos de entrada y salida; depende de `domain`.
- **`PedidosUseCases.java`**: interfaz única de entrada con las operaciones de crear, consultar, listar, cancelar, entregar y expirar pedidos.
- **`infrastructure/`**: API REST, tarea programada, persistencia PostgreSQL/JPA, adaptadores simulados y configuración Spring.
- **`src/test/`**: pruebas de cada módulo. Los objetos en `application/src/test/.../fake/` son dobles de prueba, no otra opción de almacenamiento para ejecutar la aplicación.
- **`application.properties`**: configuración única de PostgreSQL, JPA, servidor y tarea programada.
- **`scripts/check_api.sh`**: comprobaciones de la API con `curl`.
- **`pom.xml`**: el de la raíz organiza los módulos; cada módulo declara sus dependencias en su propio archivo.
- **`.mvn/`, `mvnw` y `mvnw.cmd`**: Maven Wrapper para ejecutar Maven en macOS/Linux y Windows.
- **`README.md`**: instrucciones rápidas de ejecución.
- **`GUIDE.md`**: guía para recrear el proyecto paso a paso.
