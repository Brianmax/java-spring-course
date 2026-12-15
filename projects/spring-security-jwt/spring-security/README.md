# API de productos con Spring Security y JWT

Este proyecto ejecuta una API de lectura de productos con Java 21, Spring Boot 4.1.2, Spring MVC, Spring Data JPA y PostgreSQL. Incluye el catálogo inicial con identificadores estables, autenticación con usuarios persistidos y contraseñas BCrypt, emisión de JWT y validación de tokens para acceder a los productos.

El código está organizado en `controller` (rutas HTTP), `service` (productos y autenticación), `repository` (persistencia), `entities` (modelo JPA), `dto` (datos de login) y `config` (seguridad y usuario inicial). `JwtApplication` y la configuración de los productos iniciales están en el paquete raíz.

## Requisitos

- JDK 21.
- Un servicio PostgreSQL autorizado, existente y accesible.
- Maven Wrapper incluido; descarga Maven 3.9.11 al primer uso.

Cada estudiante o copia de trabajo necesita una base PostgreSQL **nueva, vacía, dedicada y desechable**, asignada por quien administra el servicio. Se puede reutilizar un servicio PostgreSQL autorizado que ya esté disponible, pero no se debe compartir la base entre estudiantes o copias. Nunca se debe usar la base de referencia, una base de otra persona ni una base con datos que deban conservarse.

Antes de iniciar, solicita al administrador el nombre de tu base dedicada y credenciales propias con permiso para crear y actualizar tablas en ella. Si no existe una base asignada, pide al administrador que la cree en el servicio autorizado junto con un usuario exclusivo para esa base. No crees contenedores ni ejecutes comandos de creación o concesión de permisos en una base compartida sin autorización.

Hibernate usa `ddl-auto=update`: crea o ajusta las tablas de productos y usuarios y no elimina filas. La aplicación inserta los productos iniciales únicamente cuando su tabla está vacía. También crea el usuario `george123` si no existe, almacenando un hash BCrypt de `app.demo.password`; cambiar esta propiedad no actualiza la contraseña de un usuario existente.

## Configuración de conexión

Como en `spring-introduccion`, `application.properties` incluye valores locales por defecto. Sin variables de entorno, intenta conectarse a `jdbc:postgresql://localhost:5432/jwt` con usuario `postgres` y contraseña de ejemplo `admin`. Usa estos valores solo en una instancia PostgreSQL local propia y si esa base es nueva, dedicada y desechable; en un servidor compartido, usa el usuario exclusivo asignado. La aplicación no crea la base de datos. Si tu base asignada tiene otros valores, configura estas variables de entorno para el proceso o la configuración de ejecución del IDE:

| Variable | Uso |
|---|---|
| `DB_URL` | URL JDBC de tu base dedicada; por defecto `jdbc:postgresql://localhost:5432/jwt`. Sustituye el valor por el nombre asignado por el administrador. |
| `DB_USERNAME` | Usuario PostgreSQL asignado a tu base; por defecto `postgres` para la configuración local de ejemplo. |
| `DB_PASSWORD` | Contraseña del usuario; por defecto `admin` solo para la configuración local de ejemplo. No guardes contraseñas reales en el repositorio. |
| `SERVER_PORT` | Puerto HTTP opcional; predeterminado `8080`. |

En una terminal o configuración de ejecución de IntelliJ IDEA, define `DB_URL`, `DB_USERNAME` y `DB_PASSWORD` con los valores asignados a tu propia base si no usas los valores locales de ejemplo. Puedes definir `SERVER_PORT=8080` o usar el puerto predeterminado. No incluyas contraseñas reales en comandos guardados, archivos versionados ni capturas.

`application.properties` incluye valores de prueba para `app.jwt.secret-b64`, `app.jwt.issuer`, `app.demo.username` y `app.demo.password`. El usuario inicial es `george123` y su contraseña de prueba es `123456`.

El usuario PostgreSQL necesita permisos de lectura/escritura y creación/actualización de tablas en la base asignada. Si el servidor no inicia, revisa que PostgreSQL esté disponible, la base exista y las variables de conexión correspondan a esa base.

## Compilar y ejecutar

Desde `projects/spring-security-jwt/spring-security`:

```sh
./mvnw -version
./mvnw clean package
./mvnw spring-boot:run
```

Para ejecución desde IntelliJ IDEA, abre `spring-security/pom.xml` como proyecto Maven, selecciona un JDK 21 y espera a que Maven resuelva dependencias. Define `DB_URL`, `DB_USERNAME` y `DB_PASSWORD` y, de forma opcional, `SERVER_PORT` en la configuración de ejecución de `com.tienda.jwt.JwtApplication`; después ejecuta su método `main`.

## API disponible

- `POST /api/auth/login`: recibe `username` y `password` en un JSON y devuelve `accessToken`, `tokenType` y `expiresIn`. El token dura 300 segundos y su emisor es `jwt-spring-security`.
- `GET /api/products`: requiere un JWT y devuelve el catálogo ordenado por identificador (productos 1–3).
- `GET /api/products/{id}`: requiere un JWT y devuelve el producto existente; un identificador inexistente produce HTTP 404.

Para consultar productos, envía el token recibido en la cabecera `Authorization: Bearer <accessToken>`. Spring Security valida su firma, vigencia y emisor. La ruta raíz `/` no está habilitada. La colección de verificación técnica está fuera de este directorio.
