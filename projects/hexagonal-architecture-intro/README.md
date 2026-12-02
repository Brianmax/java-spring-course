# hexagonal-architecture-intro

Starter para comenzar un proyecto de arquitectura hexagonal con Java 21, Maven y Spring Boot 4.1.2.

## Módulos

- `domain`: dominio independiente, sin dependencias de producción.
- `application`: casos de uso y puertos; depende de `domain`.
- `infrastructure`: inicializador Spring Boot, adaptadores Spring MVC, validación y persistencia JPA con PostgreSQL.

`domain` y `application` están intencionalmente vacíos y cada uno contiene únicamente su `pom.xml`. `infrastructure` contiene la clase de inicio y la configuración mínima de la conexión, pero todavía no hay lógica de negocio ni endpoints HTTP. Por eso `GET /` responde `404 Not Found`.

## Base de datos local

La configuración predeterminada reutiliza PostgreSQL en `localhost:5432`, la base de datos `pedidos` ya existente, y el usuario `postgres` con contraseña `admin`. No crea tablas ni datos (`spring.jpa.hibernate.ddl-auto=none`). Puedes cambiar la conexión mediante `POSTGRES_URL`, `POSTGRES_USER` y `POSTGRES_PASSWORD`.

## Ejecutar

```sh
./mvnw --version
./mvnw verify
./mvnw -pl infrastructure spring-boot:run
```

También puedes iniciar `HexagonalArchitectureIntroApplication` directamente desde IntelliJ IDEA con Java 21.

Para crear y ejecutar el JAR ejecutable:

```sh
./mvnw package
java -jar infrastructure/target/infrastructure-1.0.0-SNAPSHOT.jar
```
