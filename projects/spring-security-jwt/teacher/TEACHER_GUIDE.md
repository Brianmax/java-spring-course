# Guía docente: autenticación JWT con Spring Security

## Propósito, alcance e identidad del punto de partida

Esta guía transforma una copia del baseline verificado de la API de productos en la referencia completa. El resultado agrega autenticación con contraseña BCrypt y tokens JWT firmados, y exige un JWT válido para leer productos. La guía sirve para construir y comprobar la solución; no contiene roles ni permisos diferenciados.

El punto de partida es el baseline congelado con identidad:

```text
de5bd5a06cd6085ef82894d961c87f2754928684c9717d05793926e2ff87fa35
```

La copia de trabajo debe contener los once archivos del snapshot, incluidos sus archivos sin seguimiento en Git; no copies `target/` ni uses Git HEAD como sustituto. No trabajes directamente en `projects/spring-security-jwt/baseline/`: conserva ese directorio sin cambios. En una copia local del repositorio, ejecuta desde la raíz este comando de allowlist. `copy2` conserva los permisos del wrapper; el comando no copia archivos adicionales ni sobrescribe una carpeta de trabajo existente:

```sh
python3 - <<'PY'
from pathlib import Path
from shutil import copy2

source = Path("projects/spring-security-jwt/baseline")
target = Path("./spring-security-jwt-work")
files = [
    ".mvn/wrapper/maven-wrapper.properties",
    "README.md",
    "mvnw",
    "mvnw.cmd",
    "pom.xml",
    "src/main/java/com/tienda/jwt/JwtApplication.java",
    "src/main/java/com/tienda/jwt/product/Product.java",
    "src/main/java/com/tienda/jwt/product/ProductConfiguration.java",
    "src/main/java/com/tienda/jwt/product/ProductController.java",
    "src/main/java/com/tienda/jwt/product/ProductRepository.java",
    "src/main/resources/application.properties",
]

if target.exists():
    raise SystemExit("El directorio de destino ya existe; elige una ruta nueva.")

target.mkdir(parents=True)
for relative_path in files:
    source_file = source / relative_path
    if source_file.is_symlink() or not source_file.is_file():
        raise SystemExit("Falta un archivo esperado o es un enlace simbólico: " + relative_path)
    destination = target / relative_path
    destination.parent.mkdir(parents=True, exist_ok=True)
    copy2(source_file, destination)

print("Copiados los once archivos permitidos a:", target)
PY
```

Después cambia al directorio que será la raíz del proyecto de trabajo:

```sh
cd ./spring-security-jwt-work
```

En un entorno de reconstrucción aislado, el coordinador entrega ya el mismo baseline sanitizado como entrada. Trabaja en la copia de escritura que indique ese entorno; no accedas al checkout del curso, la solución de referencia, la colección del coordinador, otros intentos ni archivos privados del anfitrión.

La versión congelada contiene once archivos:

| Estado tras completar | Archivo del baseline |
|---|---|
| Sin cambios | `.mvn/wrapper/maven-wrapper.properties` |
| Sin cambios; conserva permiso ejecutable | `mvnw` |
| Sin cambios | `mvnw.cmd` |
| Sin cambios | `src/main/java/com/tienda/jwt/JwtApplication.java` |
| Sin cambios | `src/main/java/com/tienda/jwt/product/Product.java` |
| Sin cambios | `src/main/java/com/tienda/jwt/product/ProductConfiguration.java` |
| Sin cambios | `src/main/java/com/tienda/jwt/product/ProductController.java` |
| Sin cambios | `src/main/java/com/tienda/jwt/product/ProductRepository.java` |
| Modificado | `pom.xml` |
| Modificado | `src/main/resources/application.properties` |
| Modificado; reemplaza la explicación de API sin autenticación | `README.md` |

Se agregan seis archivos:

- `src/main/java/com/tienda/jwt/auth/ApiErrorHandler.java`
- `src/main/java/com/tienda/jwt/auth/AuthController.java`
- `src/main/java/com/tienda/jwt/security/SecurityConfig.java`
- `src/main/java/com/tienda/jwt/user/AppUser.java`
- `src/main/java/com/tienda/jwt/user/AppUserRepository.java`
- `src/main/java/com/tienda/jwt/user/UserConfiguration.java`

No modifiques los archivos del producto que ya proporciona el baseline. En particular, no hagas cambios cosméticos a `ProductConfiguration.java` ni `ProductController.java`. La API, persistencia y catálogo inicial son comportamiento prerrequisito, no parte de esta transformación.

## Resultado esperado y límites de seguridad

La aplicación debe ofrecer:

- `POST /api/auth/login`: valida el usuario guardado en PostgreSQL y devuelve un JWT firmado HS256 de 15 minutos.
- `GET /api/products` y `GET /api/products/{id}`: requieren el encabezado `Authorization: Bearer <token>`.
- Credenciales inválidas o usuario desconocido: mismo error genérico HTTP 401.
- Campos de login faltantes o JSON malformado: HTTP 400.
- Token ausente, malformado, alterado o vencido: HTTP 401.
- Producto inexistente con autenticación válida: HTTP 404.

Autenticación confirma quién es el usuario. Autorización decide qué puede hacer. Este alcance enseña autenticación y protege las rutas con el requisito general “autenticado”; **no implementa roles, permisos, ni reglas de autorización por usuario**. La cuenta de muestra no recibe autoridades. Cualquier usuario autenticado tiene el mismo acceso de lectura al catálogo.

Un JWT firmado no está cifrado: sus encabezados y claims se pueden leer. La clave HS256 permite firmar y verificar, por lo que debe mantenerse secreta. El token predeterminado dura 900 segundos (15 minutos). El validador predeterminado de Spring verifica el emisor y los tiempos estándar, con su tolerancia de reloj predeterminada (60 segundos); esto no agrega renovación. No hay refresh tokens, revocación, logout, registro ni control de propiedad de recursos. La aplicación es didáctica, no lista para producción. Todo tráfico fuera de localhost requiere HTTPS y una gestión de claves adecuada.

La cadena de filtros es stateless y espera el bearer token en el encabezado explícito `Authorization`. Por eso se desactiva CSRF en este ejemplo y también se deshabilitan formularios, Basic y logout de sesión. No generalices esta decisión a una aplicación que autentique con cookies: en ese diseño sí puede ser necesario proteger solicitudes contra CSRF. Las rutas no autorizadas por la configuración terminan en denegación por defecto. Se permiten los despachos `ERROR` para que un error de controlador —por ejemplo, producto inexistente— conserve su respuesta 404 en vez de ser reemplazado por un 403 durante el despacho de error. El permiso es solo para el despacho de error, no para la solicitud original.

## Requisitos, base de datos y secretos

Se requiere Java 21, el Maven Wrapper provisto (Maven 3.9.11) y PostgreSQL. La aplicación usa una sola configuración `application.properties`, sin perfiles, H2 ni Docker Compose.

Python 3 (bibliotecas estándar) se usa para generar la clave aleatoria y ejecutar las comprobaciones manuales inline. Node.js/Newman no son necesarios para reconstruir la guía; la colección Postman es material de verificación externo que ejecuta el coordinador después.

El entorno de reconstrucción aislado proporciona, cuando están disponibles, `ATTEMPT_DB_URL`, `ATTEMPT_DB_USER` y `ATTEMPT_DB_PASSWORD` para una base vacía y desechable ya asignada a ese intento. Mapéalas a `DB_URL`, `DB_USERNAME` y `DB_PASSWORD`, respectivamente. Si no están presentes, el instructor debe usar credenciales de una base propia, nueva, vacía y dedicada, provisionada mediante un servicio PostgreSQL autorizado. No reutilices las bases de referencia, del baseline, compartidas ni valiosas; no intentes conectarte al contenedor del anfitrión desde un entorno aislado.

La base debe existir antes de arrancar. La cuenta necesita conectarse y crear/ajustar tablas en el esquema. Hibernate tiene `spring.jpa.hibernate.ddl-auto=update`: crea o modifica tablas y **no borra** datos. Usa una base desechable; no cambies un esquema que contenga datos importantes. La siembra de productos del baseline solo inserta el catálogo si `products` está vacía. La siembra del usuario es idempotente: crea el usuario `student` solo si no existe. Cambiar `DEMO_PASSWORD` en un reinicio no actualiza la contraseña guardada; para probar una contraseña nueva, usa una base vacía propia. No borres filas para “reiniciar” una base compartida.

Configura las variables del proceso sin escribir contraseñas o claves en comandos, archivos del proyecto ni historial. En la copia de trabajo, puedes definir las credenciales mediante preguntas interactivas del shell. Si el runner proporciona las variables de intento:

```sh
export DB_URL="${ATTEMPT_DB_URL:?Falta ATTEMPT_DB_URL}"
export DB_USERNAME="${ATTEMPT_DB_USER:?Falta ATTEMPT_DB_USER}"
export DB_PASSWORD="${ATTEMPT_DB_PASSWORD:?Falta ATTEMPT_DB_PASSWORD}"
```

Para un entorno propio sin esas variables, solicita el URL JDBC y usuario a quien administra PostgreSQL, y lee los valores localmente:

```sh
printf 'URL JDBC de la base dedicada: '
IFS= read -r DB_URL
printf 'Usuario PostgreSQL: '
IFS= read -r DB_USERNAME
printf 'Contraseña PostgreSQL: '
IFS= read -r -s DB_PASSWORD
printf '\n'
export DB_URL DB_USERNAME DB_PASSWORD
```

El puerto HTTP se puede elegir sin secreto; para este ejemplo se usa `18080`:

```sh
export SERVER_PORT=18080
export DEMO_USERNAME=student
```

Lee la contraseña de muestra sin mostrarla ni incluirla en el historial. Usa al menos 12 caracteres y no más de 72 bytes UTF-8, el límite práctico de BCrypt:

```sh
printf 'Contraseña nueva para el usuario de demostración: '
IFS= read -r -s DEMO_PASSWORD
printf '\n'
export DEMO_PASSWORD
```

Para un entorno automatizado donde no sea práctico escribirla interactivamente, genera y asigna una contraseña aleatoria sin imprimirla:

```sh
export DEMO_PASSWORD="$(python3 -c 'import secrets; print(secrets.token_urlsafe(24))')"
```

La variable queda disponible para el proceso en ese shell. El valor aleatorio tiene longitud apropiada para este ejemplo y no se añade al historial del comando.

Genera una clave HS256 aleatoria de 32 bytes o más con la biblioteca estándar de Python. La salida queda asignada a la variable del proceso, no se imprime en la terminal:

```sh
export JWT_SECRET_B64="$(python3 -c 'import base64,secrets; print(base64.b64encode(secrets.token_bytes(32)).decode())')"
export JWT_ISSUER=spring-security-jwt-course
export JWT_LIFETIME_SECONDS=900
```

Conserva `JWT_SECRET_B64` solo en el entorno privado del proceso. Si necesitas compartirlo entre terminales para las comprobaciones, guárdalo únicamente en un archivo temporal de permisos restringidos, no en el repositorio, y bórralo al terminar. No lo imprimas ni lo copies a informes. Una clave nueva invalida todos los tokens firmados por una clave anterior.

## Hitos de implementación y compilación

### Hito 1: dependencias y configuración de aplicación

El baseline ya contiene el inicializador, la API, el mapeo de productos y PostgreSQL. No vuelvas a implementar esas piezas. Modifica `pom.xml` para añadir Spring Security y su soporte Resource Server/Nimbus. Modifica `application.properties` para añadir la contraseña de demostración, la clave de firma, emisor y duración. El resto de la configuración de PostgreSQL y el puerto se conserva.

Reemplaza `pom.xml` por este contenido completo:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 https://maven.apache.org/xsd/maven-4.0.0.xsd">
    <modelVersion>4.0.0</modelVersion>

    <parent>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-parent</artifactId>
        <version>4.1.2</version>
        <relativePath/>
    </parent>

    <groupId>com.tienda</groupId>
    <artifactId>spring-security-jwt</artifactId>
    <version>1.0.0-SNAPSHOT</version>

    <properties>
        <java.version>21</java.version>
        <project.build.sourceEncoding>UTF-8</project.build.sourceEncoding>
    </properties>

    <dependencies>
        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-webmvc</artifactId>
        </dependency>
        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-data-jpa</artifactId>
        </dependency>
        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-security</artifactId>
        </dependency>
        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-oauth2-resource-server</artifactId>
        </dependency>
        <dependency>
            <groupId>org.postgresql</groupId>
            <artifactId>postgresql</artifactId>
            <scope>runtime</scope>
        </dependency>
    </dependencies>

    <build>
        <plugins>
            <plugin>
                <groupId>org.springframework.boot</groupId>
                <artifactId>spring-boot-maven-plugin</artifactId>
            </plugin>
        </plugins>
    </build>
</project>
```

Reemplaza `src/main/resources/application.properties` por este contenido:

```properties
spring.datasource.url=${DB_URL}
spring.datasource.username=${DB_USERNAME}
spring.datasource.password=${DB_PASSWORD}
spring.jpa.hibernate.ddl-auto=update
spring.jpa.open-in-view=false
server.port=${SERVER_PORT:8080}
app.demo.username=${DEMO_USERNAME:student}
app.demo.password=${DEMO_PASSWORD}
app.jwt.secret-b64=${JWT_SECRET_B64}
app.jwt.issuer=${JWT_ISSUER:spring-security-jwt-course}
app.jwt.lifetime-seconds=${JWT_LIFETIME_SECONDS:900}
```

**Checkpoint 1:** comprueba la versión del wrapper y que el proyecto todavía compila con el nuevo classpath:

```sh
./mvnw -version
./mvnw clean package -DskipTests
```

Esta comprobación compila y empaqueta; no ejecuta pruebas. Aún no inicies la aplicación: las clases de autenticación y seguridad se agregan en los siguientes hitos.

### Hito 2: usuario persistido y autenticador de contraseñas

El usuario de muestra vive en PostgreSQL. `AppUser` conserva el nombre y el hash, nunca la contraseña original. `UserConfiguration` entrega usuarios a `DaoAuthenticationProvider` mediante `UserDetailsService`; BCrypt codifica solo la contraseña inicial. La colección de autoridades vacía es intencional: el alcance no añade roles ni permisos.

Crea `src/main/java/com/tienda/jwt/user/AppUser.java`:

```java
package com.tienda.jwt.user;

import jakarta.persistence.Entity;
import jakarta.persistence.Id;
import jakarta.persistence.Table;

@Entity
@Table(name = "app_users")
public class AppUser {
    @Id
    private String username;
    private String passwordHash;

    protected AppUser() {
    }

    public AppUser(String username, String passwordHash) {
        this.username = username;
        this.passwordHash = passwordHash;
    }

    public String getUsername() {
        return username;
    }

    public String getPasswordHash() {
        return passwordHash;
    }
}
```

Crea `src/main/java/com/tienda/jwt/user/AppUserRepository.java`:

```java
package com.tienda.jwt.user;

import org.springframework.data.jpa.repository.JpaRepository;

public interface AppUserRepository extends JpaRepository<AppUser, String> {
}
```

Crea `src/main/java/com/tienda/jwt/user/UserConfiguration.java`:

```java
package com.tienda.jwt.user;

import java.util.Collections;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.CommandLineRunner;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.security.core.userdetails.User;
import org.springframework.security.core.userdetails.UserDetailsService;
import org.springframework.security.core.userdetails.UsernameNotFoundException;
import org.springframework.security.crypto.password.PasswordEncoder;

@Configuration
public class UserConfiguration {
    @Bean
    UserDetailsService userDetailsService(AppUserRepository users) {
        return username -> users.findById(username)
                .map(user -> User.withUsername(user.getUsername())
                        .password(user.getPasswordHash())
                        .authorities(Collections.emptyList())
                        .build())
                .orElseThrow(() -> new UsernameNotFoundException("User not found"));
    }

    @Bean
    CommandLineRunner seedUser(AppUserRepository users, PasswordEncoder encoder,
                               @Value("${app.demo.username}") String username,
                               @Value("${app.demo.password}") String password) {
        return args -> {
            if (password == null || password.isBlank()) {
                throw new IllegalStateException("DEMO_PASSWORD must be configured");
            }

            users.findById(username)
                    .orElseGet(() -> users.save(new AppUser(username, encoder.encode(password))));
        };
    }
}
```

**Checkpoint 2:** las clases ya tienen sus dependencias declaradas y sus tipos se pueden compilar, aunque todavía no está completa la cadena de seguridad de la aplicación:

```sh
./mvnw -B -ntp package -DskipTests
```

### Hito 3: validación y firma de tokens, luego login y errores

El login y la validación del bearer token son dos operaciones relacionadas pero distintas:

1. En `/api/auth/login`, `AuthenticationManager` consulta el `UserDetailsService` y el proveedor DAO compara la contraseña recibida con el hash BCrypt persistido. Solo después de una autenticación correcta se crea el JWT.
2. `JwtEncoder` crea claims `iss`, `sub`, `iat` y `exp`, y firma el token con HS256. La firma detecta modificaciones; no oculta los claims.
3. Para cada solicitud protegida, el Resource Server incorporado de Spring extrae `Authorization: Bearer ...`, verifica firma, algoritmo, emisor y tiempos, y crea el principal autenticado. No se implementa un filtro JWT propio.
4. `SecurityFilterChain` exige autenticación para `/api/products/**`; el controlador y su repositorio de productos ya están en el baseline.

Crea `src/main/java/com/tienda/jwt/security/SecurityConfig.java`:

```java
package com.tienda.jwt.security;

import java.util.Base64;

import jakarta.servlet.DispatcherType;
import javax.crypto.SecretKey;
import javax.crypto.spec.SecretKeySpec;

import com.nimbusds.jose.jwk.source.ImmutableSecret;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.http.HttpStatus;
import org.springframework.security.authentication.AuthenticationManager;
import org.springframework.security.authentication.dao.DaoAuthenticationProvider;
import org.springframework.security.config.Customizer;
import org.springframework.security.config.annotation.authentication.configuration.AuthenticationConfiguration;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.config.http.SessionCreationPolicy;
import org.springframework.security.core.userdetails.UserDetailsService;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.security.oauth2.jose.jws.MacAlgorithm;
import org.springframework.security.oauth2.jwt.JwtDecoder;
import org.springframework.security.oauth2.jwt.JwtEncoder;
import org.springframework.security.oauth2.jwt.JwtValidators;
import org.springframework.security.oauth2.jwt.NimbusJwtDecoder;
import org.springframework.security.oauth2.jwt.NimbusJwtEncoder;
import org.springframework.security.web.SecurityFilterChain;
import org.springframework.security.web.authentication.HttpStatusEntryPoint;

@Configuration
public class SecurityConfig {
    @Bean
    PasswordEncoder passwordEncoder() {
        return new BCryptPasswordEncoder();
    }

    @Bean
    SecretKey jwtKey(@Value("${app.jwt.secret-b64}") String encoded) {
        byte[] bytes = Base64.getDecoder().decode(encoded);
        if (bytes.length < 32) {
            throw new IllegalArgumentException("JWT secret must contain at least 32 bytes");
        }
        return new SecretKeySpec(bytes, "HmacSHA256");
    }

    @Bean
    JwtEncoder jwtEncoder(SecretKey key) {
        return new NimbusJwtEncoder(new ImmutableSecret<>(key));
    }

    @Bean
    JwtDecoder jwtDecoder(SecretKey key, @Value("${app.jwt.issuer}") String issuer) {
        NimbusJwtDecoder decoder = NimbusJwtDecoder.withSecretKey(key)
                .macAlgorithm(MacAlgorithm.HS256)
                .build();
        decoder.setJwtValidator(JwtValidators.createDefaultWithIssuer(issuer));
        return decoder;
    }

    @Bean
    DaoAuthenticationProvider daoAuthenticationProvider(UserDetailsService users, PasswordEncoder encoder) {
        DaoAuthenticationProvider provider = new DaoAuthenticationProvider(users);
        provider.setPasswordEncoder(encoder);
        return provider;
    }

    @Bean
    AuthenticationManager authenticationManager(AuthenticationConfiguration configuration) throws Exception {
        return configuration.getAuthenticationManager();
    }

    @Bean
    SecurityFilterChain securityFilterChain(HttpSecurity http, DaoAuthenticationProvider provider) throws Exception {
        return http
                .csrf(csrf -> csrf.disable())
                .formLogin(form -> form.disable())
                .httpBasic(basic -> basic.disable())
                .logout(logout -> logout.disable())
                .sessionManagement(session -> session
                        .sessionCreationPolicy(SessionCreationPolicy.STATELESS))
                .authenticationProvider(provider)
                .authorizeHttpRequests(auth -> auth
                        .dispatcherTypeMatchers(DispatcherType.ERROR).permitAll()
                        .requestMatchers("/api/auth/login").permitAll()
                        .requestMatchers("/api/products/**").authenticated()
                        .anyRequest().denyAll())
                .exceptionHandling(errors -> errors.authenticationEntryPoint(
                        new HttpStatusEntryPoint(HttpStatus.UNAUTHORIZED)))
                .oauth2ResourceServer(oauth -> oauth.jwt(Customizer.withDefaults()))
                .build();
    }
}
```

Crea `src/main/java/com/tienda/jwt/auth/AuthController.java`:

```java
package com.tienda.jwt.auth;

import java.time.Instant;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.security.authentication.AuthenticationManager;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.AuthenticationException;
import org.springframework.security.oauth2.jose.jws.MacAlgorithm;
import org.springframework.security.oauth2.jwt.JwsHeader;
import org.springframework.security.oauth2.jwt.JwtClaimsSet;
import org.springframework.security.oauth2.jwt.JwtEncoder;
import org.springframework.security.oauth2.jwt.JwtEncoderParameters;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/auth")
public class AuthController {
    private final AuthenticationManager authenticationManager;
    private final JwtEncoder encoder;
    private final String issuer;
    private final long lifetime;

    public AuthController(AuthenticationManager authenticationManager, JwtEncoder encoder,
                          @Value("${app.jwt.issuer}") String issuer,
                          @Value("${app.jwt.lifetime-seconds:900}") long lifetime) {
        this.authenticationManager = authenticationManager;
        this.encoder = encoder;
        this.issuer = issuer;
        this.lifetime = lifetime;
    }

    @PostMapping("/login")
    LoginResponse login(@RequestBody LoginRequest request) {
        if (request == null
                || request.username() == null
                || request.username().isBlank()
                || request.password() == null
                || request.password().isBlank()) {
            throw new InvalidLoginRequest();
        }

        try {
            var authentication = authenticationManager.authenticate(
                    new UsernamePasswordAuthenticationToken(request.username(), request.password()));
            Instant now = Instant.now();
            var claims = JwtClaimsSet.builder()
                    .issuer(issuer)
                    .subject(authentication.getName())
                    .issuedAt(now)
                    .expiresAt(now.plusSeconds(lifetime))
                    .build();
            var header = JwsHeader.with(MacAlgorithm.HS256).build();
            var token = encoder.encode(JwtEncoderParameters.from(header, claims)).getTokenValue();
            return new LoginResponse(token, "Bearer", lifetime);
        } catch (AuthenticationException ex) {
            throw new InvalidCredentials();
        }
    }

    record LoginRequest(String username, String password) {
    }

    record LoginResponse(String accessToken, String tokenType, long expiresIn) {
    }

    static class InvalidLoginRequest extends RuntimeException {
    }

    static class InvalidCredentials extends RuntimeException {
    }
}
```

Crea `src/main/java/com/tienda/jwt/auth/ApiErrorHandler.java`:

```java
package com.tienda.jwt.auth;

import java.util.Map;
import org.springframework.http.HttpStatus;
import org.springframework.http.converter.HttpMessageNotReadableException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestControllerAdvice;

@RestControllerAdvice
public class ApiErrorHandler {
    @ExceptionHandler(HttpMessageNotReadableException.class)
    @ResponseStatus(HttpStatus.BAD_REQUEST)
    Map<String, String> malformedJson() {
        return Map.of("error", "invalid_request");
    }

    @ExceptionHandler(AuthController.InvalidLoginRequest.class)
    @ResponseStatus(HttpStatus.BAD_REQUEST)
    Map<String, String> invalidLogin() {
        return Map.of("error", "invalid_request");
    }

    @ExceptionHandler(AuthController.InvalidCredentials.class)
    @ResponseStatus(HttpStatus.UNAUTHORIZED)
    Map<String, String> invalidCredentials() {
        return Map.of("error", "invalid_credentials");
    }
}
```

**Checkpoint 3:** ahora que están presentes todas las clases que el contexto necesita, compila y empaqueta:

```sh
./mvnw clean package -DskipTests
```

No se crean pruebas automatizadas. `-DskipTests` solo evita ejecutar pruebas; la evidencia de comportamiento se obtiene con las comprobaciones manuales siguientes y con la verificación externa del coordinador.

## README técnico final

Reemplaza el `README.md` del baseline. Es importante quitar su descripción de rutas sin autenticación, que deja de ser cierta. El bloque exterior usa cuatro acentos invertidos porque el README final contiene ejemplos de comandos delimitados con tres:

````markdown
# API de productos protegida con JWT

Este proyecto ejecuta una API de lectura de productos autenticada con Spring Security y JWT. Usa Java 21, Spring Boot 4.1.2, Spring MVC, Spring Data JPA, PostgreSQL y Maven Wrapper 3.9.11. El usuario de demostración predeterminado es `student`.

## Requisitos y base de datos

- JDK 21.
- PostgreSQL y una base nueva, vacía y desechable para esta copia del proyecto.
- Maven Wrapper incluido.

No conectes la aplicación a una base de referencia, baseline, compartida o con datos que deban conservarse. Hibernate tiene `spring.jpa.hibernate.ddl-auto=update`: crea o ajusta las tablas `app_users` y `products`, pero no borra datos. El catálogo se inserta solo si `products` está vacía. El usuario de demostración se crea solo cuando `app_users` no contiene ese nombre. Cambiar `DEMO_PASSWORD` después de la primera creación no cambia el hash guardado.

Configura las variables de entorno del proceso: `DB_URL`, `DB_USERNAME`, `DB_PASSWORD`, `JWT_SECRET_B64` y `DEMO_PASSWORD`. `SERVER_PORT` es opcional y predeterminado es `8080`. `JWT_SECRET_B64` debe contener al menos 32 bytes aleatorios codificados en Base64; mantenla secreta. `DEMO_PASSWORD` se almacena como hash BCrypt y debe tener entre 12 y 72 bytes UTF-8 para este ejemplo.

## Compilar y ejecutar

Desde el directorio de esta copia:

```sh
./mvnw -version
./mvnw clean package
./mvnw spring-boot:run
```

En IntelliJ IDEA, abre `pom.xml` como proyecto Maven, usa JDK 21 y espera que Maven resuelva dependencias. Configura las variables requeridas en la configuración de ejecución de `com.tienda.jwt.JwtApplication`.

## API

- `POST /api/auth/login`: acepta JSON con `username` y `password`. Correcto: HTTP 200 con `accessToken`, `tokenType` (`Bearer`) y `expiresIn` (900 segundos por defecto). Credenciales incorrectas o usuario desconocido: HTTP 401 con `{"error":"invalid_credentials"}`. Campos ausentes/en blanco o JSON malformado: HTTP 400 con `{"error":"invalid_request"}`.
- `GET /api/products`: devuelve el catálogo si lleva un JWT válido en `Authorization: Bearer <token>`.
- `GET /api/products/{id}`: devuelve el producto o HTTP 404 si el producto no existe; requiere el mismo bearer token.

Las rutas de productos no aceptan sesión por cookie ni HTTP Basic. La ruta raíz `/` no forma parte de la API permitida; la regla de denegación por defecto la bloquea junto con cualquier otra ruta no configurada. Un token vencido o no válido produce HTTP 401.

Este material es un ejemplo educativo, no una configuración lista para producción. No incluye roles/permisos, refresh tokens, revocación, logout, registro ni propiedad de recursos. No uses JWT sin HTTPS fuera de un entorno local controlado.
````

## Construcción, arranque y comportamiento

Con las variables definidas y desde la raíz de la copia de trabajo:

```sh
./mvnw -version
./mvnw clean package
./mvnw spring-boot:run
```

El servidor se inicia en `SERVER_PORT` o en 8080. La primera ejecución puede descargar Maven/dependencias y requiere acceso a los repositorios configurados. Usa una nueva base dedicada para cada reconstrucción; no repuntes `DB_URL` a la base de referencia o la del baseline. La tabla de usuarios guarda hashes BCrypt. La contraseña de configuración no actualiza usuarios que ya existen.

### Arranque interactivo opcional

Si solo quieres dejar el servidor en primer plano, inicia desde la raíz de la copia:

```sh
./mvnw spring-boot:run
```

Detén este servidor con Ctrl+C antes de usar la comprobación autogestionada siguiente. Elige un `SERVER_PORT` libre y no ejecutes dos instancias a la vez. La comprobación revisa el puerto antes de iniciar; si está ocupado, falla sin detener ningún proceso ajeno.

### Comprobación autogestionada de comportamiento

Ejecuta el bloque completo en el mismo shell donde configuraste `DB_URL`, `DB_USERNAME`, `DB_PASSWORD`, `DEMO_PASSWORD` y `JWT_SECRET_B64`. Verifica primero que la aplicación no siga ejecutándose en primer plano. El bloque es un subshell con `set -eu`: si una comprobación falla, devuelve un estado distinto de cero al shell llamador, detiene y espera únicamente al JAR que él mismo inició, y conserva el log privado indicando su ruta. Si todo pasa, detiene ese proceso y elimina su carpeta temporal. No crea archivos de prueba ni imprime contraseñas, claves o tokens.

```sh
(
  set -eu
  umask 077
  : "${SERVER_PORT:=18080}"
  export SERVER_PORT
  RUNTIME_DIR="$(mktemp -d "${TMPDIR:-/tmp}/jwt-guide.XXXXXX")"
  LOG_PATH="$RUNTIME_DIR/application.log"
  : > "$LOG_PATH"
  APP_PID=""

  finish() {
    cleanup_exit_code=$?
    trap - EXIT INT TERM
    if [ -n "$APP_PID" ]; then
      if kill -0 "$APP_PID" 2>/dev/null; then
        kill -TERM "$APP_PID" 2>/dev/null || true
      fi
      wait "$APP_PID" 2>/dev/null || true
    fi
    if [ "$cleanup_exit_code" -eq 0 ]; then
      rm -rf "$RUNTIME_DIR"
    else
      printf 'Falló la comprobación. Log privado conservado en: %s\n' "$LOG_PATH"
    fi
    exit "$cleanup_exit_code"
  }

  trap finish EXIT
  trap 'exit 130' INT
  trap 'exit 143' TERM

  python3 - <<'PY'
import os
import socket
import sys

port = int(os.environ["SERVER_PORT"])
probe = socket.socket()
probe.settimeout(0.25)
try:
    if probe.connect_ex(("127.0.0.1", port)) == 0:
        print("El puerto elegido ya tiene un servidor activo; elige otro SERVER_PORT.")
        sys.exit(1)
finally:
    probe.close()

sock = socket.socket()
sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
try:
    sock.bind(("127.0.0.1", port))
except OSError:
    print("El puerto elegido no está disponible; elige otro SERVER_PORT.")
    sys.exit(1)
finally:
    sock.close()
PY

  java -jar target/spring-security-jwt-1.0.0-SNAPSHOT.jar \
    >"$LOG_PATH" 2>&1 &
  APP_PID=$!

  python3 - "$APP_PID" <<'PY'
import os
import sys
import time
import urllib.error
import urllib.request

pid = int(sys.argv[1])
port = os.environ["SERVER_PORT"]
url = "http://127.0.0.1:" + port + "/api/products"
deadline = time.monotonic() + 60

while time.monotonic() < deadline:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        raise SystemExit("El proceso de esta comprobación terminó antes de iniciar.")
    try:
        urllib.request.urlopen(url, timeout=1)
    except urllib.error.HTTPError as error:
        if error.code == 401:
            print("Servidor propio listo; proceso:", pid)
            break
    except Exception:
        pass
    time.sleep(1)
else:
    raise SystemExit("El proceso propio no alcanzó la respuesta 401 esperada.")
PY

  python3 - <<'PY'
import base64
import hashlib
import hmac
import json
import os
import time
import urllib.error
import urllib.request

base_url = "http://127.0.0.1:" + os.environ["SERVER_PORT"]
username = os.environ.get("DEMO_USERNAME", "student")
password = os.environ["DEMO_PASSWORD"]

def request(path, method="GET", body=None, token=None, headers=None):
    request_headers = dict(headers or {})
    if body is not None:
        request_headers["Content-Type"] = "application/json"
    if token is not None:
        request_headers["Authorization"] = "Bearer " + token
    data = body if isinstance(body, bytes) else (
        json.dumps(body).encode("utf-8") if body is not None else None
    )
    req = urllib.request.Request(
        base_url + path, data=data, headers=request_headers, method=method
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as response:
            return response.status, response.read()
    except urllib.error.HTTPError as error:
        return error.code, error.read()

def check(label, condition):
    if not condition:
        raise SystemExit("FALLÓ: " + label)
    print("OK:", label)

login_body = {"username": username, "password": password}
status, raw = request("/api/auth/login", "POST", login_body)
check("login válido devuelve HTTP 200", status == 200)
login = json.loads(raw)
token = login["accessToken"]
check("respuesta contiene Bearer y duración de 900 segundos",
      login["tokenType"] == "Bearer" and login["expiresIn"] == 900)

status, raw = request(
    "/api/auth/login", "POST",
    {"username": username, "password": "contraseña incorrecta"}
)
wrong_password = (status, raw)
check("contraseña incorrecta devuelve error genérico 401",
      status == 401 and json.loads(raw) == {"error": "invalid_credentials"})

status, raw = request(
    "/api/auth/login", "POST",
    {"username": "usuario-inexistente-987", "password": "cualquier valor"}
)
check("usuario desconocido da la misma respuesta 401",
      (status, raw) == wrong_password)

status, raw = request("/api/auth/login", "POST", {"username": username})
check("campo ausente devuelve HTTP 400",
      status == 400 and json.loads(raw) == {"error": "invalid_request"})
status, raw = request("/api/auth/login", "POST", b'{"username":')
check("JSON malformado devuelve HTTP 400",
      status == 400 and json.loads(raw) == {"error": "invalid_request"})

status, raw = request("/api/products", token=token)
products = json.loads(raw)
check("JWT permite leer los tres productos con campos estables",
      status == 200 and [p["id"] for p in products] == [1, 2, 3]
      and products[0] == {"id": 1, "name": "Café", "price": 12.5})
status, repeated_raw = request("/api/products", token=token)
check("lectura repetida devuelve el mismo catálogo",
      status == 200 and json.loads(repeated_raw) == products)

status, raw = request("/api/products/2", token=token)
check("producto 2 autenticado devuelve todos sus campos",
      status == 200
      and json.loads(raw) == {"id": 2, "name": "Té", "price": 8.75})
status, raw = request("/api/products/987654", token=token)
check("producto inexistente autenticado devuelve HTTP 404", status == 404)

status, _ = request("/api/products")
check("sin token no se obtiene el catálogo", status == 401)
status, _ = request("/api/products", headers={"Authorization": "Bearer no-es-un-jwt"})
check("token malformado no se acepta", status == 401)

parts = token.split(".")
signature = parts[2]
parts[2] = ("B" if signature[0] == "A" else "A") + signature[1:]
status, _ = request("/api/products", token=".".join(parts))
check("firma alterada se rechaza", status == 401)

def b64url(value):
    return base64.urlsafe_b64encode(value).rstrip(b"=").decode("ascii")

secret = base64.b64decode(os.environ["JWT_SECRET_B64"])
now = int(time.time())
header = b64url(json.dumps(
    {"alg": "HS256", "typ": "JWT"}, separators=(",", ":")
).encode("utf-8"))
claims = b64url(json.dumps({
    "iss": "spring-security-jwt-course",
    "sub": username,
    "iat": now - 1200,
    "exp": now - 600,
}, separators=(",", ":")).encode("utf-8"))
signing_input = header + "." + claims
signature = hmac.new(
    secret, signing_input.encode("ascii"), hashlib.sha256
).digest()
expired_token = signing_input + "." + b64url(signature)
status, _ = request("/api/products", token=expired_token)
check("JWT firmado pero vencido se rechaza sin esperar", status == 401)

basic_value = base64.b64encode(
    (username + ":" + password).encode("utf-8")
).decode("ascii")
status, _ = request(
    "/api/products", headers={"Authorization": "Basic " + basic_value}
)
check("HTTP Basic no permite leer los productos", status == 401)
status, _ = request("/api/products", headers={"Cookie": "JSESSIONID=fake-session"})
check("una cookie de sesión falsa no permite leer productos", status == 401)

print("Comprobaciones manuales terminadas; no se imprimieron tokens.")
PY
)
```

El shell comprobará el estado de salida del subshell. Un cero indica que terminaron todas las comprobaciones; cualquier estado distinto de cero es un fallo real, no debe ocultarse con `|| true`. La comprobación vencida firma el token negativo usando la misma clave del entorno; no agregues un endpoint especial. El desfase en `iat` y `exp` evita esperar. En fallo, conserva y revisa solo el log indicado; contiene mensajes de arranque, no copies ni compartas archivos de entorno o respuestas crudas.

La colección Postman completa pertenece al coordinador y permanece fuera de los materiales de entrada del reconstruidor. La API de verificación independiente ejecuta esa colección después de reconstruir; no la copies, no la crees ni la uses como guía oculta de implementación.

## Solución de problemas

- **No inicia la conexión PostgreSQL:** confirma que `DB_URL`, `DB_USERNAME` y `DB_PASSWORD` estén definidos para el proceso y pertenezcan a la base vacía dedicada de este intento. La cuenta necesita permisos para conectarse y crear/actualizar tablas. No cambies a la base de referencia o del baseline para evitar el error.
- **No se puede decodificar `JWT_SECRET_B64`:** vuelve a generarla con Python y confirma que el valor es Base64 válido con al menos 32 bytes decodificados. No compartas el valor. Reiniciar con una clave distinta invalida los tokens anteriores.
- **Login devuelve 401 tras cambiar `DEMO_PASSWORD`:** la contraseña solo se utiliza al crear el usuario inicialmente; los reinicios no reemplazan el hash guardado. Usa una nueva base desechable asignada a este intento, o conserva la contraseña original de la base. Mantén la contraseña de ejemplo por debajo de 72 bytes UTF-8.
- **Puerto ocupado o servidor no inicia:** detén primero la instancia propia anterior con Ctrl+C. El bloque autogestionado verifica el puerto antes de arrancar y no mata procesos ajenos. Selecciona otro `SERVER_PORT` libre si el conflicto persiste. Si falla, el mensaje indica la ruta del log privado; revisa el motivo y elimina únicamente esa carpeta temporal después.
- **Una ruta de productos devuelve 401:** confirma que el login dio HTTP 200 y que la solicitud lleva exactamente `Authorization: Bearer <token>`. Tokens expirados, malformados, firmados con otra clave o con emisor distinto no se aceptan. El token predeterminado dura 15 minutos.
- **La comprobación termina con error:** conserva el estado de salida no cero y revisa el log privado indicado, sin compartir tokens, claves, contraseñas ni cuerpos de respuesta. Corrige la causa y repite con la misma base desechable si su estado sigue siendo apropiado; para cambiar el usuario inicial o recuperar un estado limpio, solicita otra base propia vacía.

Al terminar, detén únicamente el proceso que iniciaste (Ctrl+C si el servidor está en primer plano). Elimina archivos locales temporales que contengan claves o informes. Pide a quien administra PostgreSQL que retire exclusivamente la base desechable creada para tu propio intento, después de confirmar que no contiene datos que deban conservarse.
