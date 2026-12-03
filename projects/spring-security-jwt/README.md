# Spring Security con JWT

Proyecto de referencia completado; la solución ejecutable está en `solution/` y la colección de verificación en `collections/completed.postman_collection.json`. Este alcance enseña autenticación (identificar al usuario) con contraseñas BCrypt y JWT, y protege un catálogo de solo lectura. No incluye roles ni permisos diferenciados, refresh tokens, logout/revocación, registro, ni propiedad de recursos. Un usuario autenticado recibe el mismo acceso de lectura que cualquier otro.

El punto de partida separado está en `baseline/`; conserva la API de productos y su persistencia PostgreSQL, pero no contiene la implementación de autenticación JWT. Su colección de prerrequisitos es `collections/baseline.postman_collection.json`. La verificación independiente confirmó PASS para la referencia (15 solicitudes/16 aserciones) y el baseline (4 solicitudes/4 aserciones). La transformación completa está documentada en `teacher/TEACHER_GUIDE.md`, que parte del baseline congelado `de5bd5a06cd6085ef82894d961c87f2754928684c9717d05793926e2ff87fa35`. Codex headless reconstruyó el proyecto en un entorno aislado usando únicamente baseline y guía; la réplica pasó la misma colección completa (15 solicitudes/16 aserciones). El tema está listo para clase dentro de este alcance educativo; consulta el registro de verificación para la evidencia y la reconciliación del reporte inicial del runner.

La clave HS256 se configura mediante `JWT_SECRET_B64` (al menos 32 bytes aleatorios codificados en Base64). No guardes la clave ni contraseñas en el repositorio. `DEMO_PASSWORD` se usa únicamente al crear el usuario inicial; la aplicación conserva su hash BCrypt. El usuario de demostración predeterminado es `student`.

## Requisitos y ejecución local

Java 21 y PostgreSQL. Usa una base de datos desechable dedicada; Hibernate `ddl-auto=update` crea/ajusta las tablas `app_users` y `products`, pero no borra filas existentes. La cuenta de base de datos necesita permisos de lectura y escritura de esquema. No apuntes el ejemplo a una base valiosa.

Configura `DB_URL`, `DB_USERNAME`, `DB_PASSWORD`, `JWT_SECRET_B64` y `DEMO_PASSWORD` en el entorno del proceso, sin mostrarlos ni incluirlos en archivos versionados. Puedes generar una clave con:

```sh
openssl rand -base64 32
```

Desde `projects/spring-security-jwt/solution`:

```sh
./mvnw -version
./mvnw clean package
./mvnw spring-boot:run
```

`SERVER_PORT` predeterminado es 8080. Endpoints: `POST /api/auth/login`, `GET /api/products`, `GET /api/products/{id}`. Login correcto devuelve `accessToken`, `tokenType: "Bearer"` y `expiresIn` (900 segundos). Credenciales incorrectas o usuario desconocido devuelven el mismo `401 {"error":"invalid_credentials"}`; campos faltantes o JSON malformado devuelven `400 {"error":"invalid_request"}`. Un JWT ausente, inválido, alterado o vencido devuelve 401 sin contenido del catálogo. Un producto inexistente autenticado devuelve 404.

La colección completa realiza 15 solicitudes y contiene 16 aserciones ejecutables. Requiere variables privadas de entorno Postman `baseUrl`, `username`, `password` y `jwtSecretB64`; el secreto se usa solo para fabricar un JWT vencido negativo, no es almacenado en la colección. La colección captura el token en una variable durante la ejecución. El catálogo persistente se inserta una sola vez cuando la tabla `products` está vacía (IDs estables 1–3); usa una base desechable nueva para la verificación. El usuario se siembra de forma idempotente.

Para correrla, usa Newman 6.2.1 y un archivo de entorno local protegido que contenga las cuatro variables requeridas. Instala esa versión con `npm install --global newman@6.2.1`. Desde la raíz del repositorio, ejecuta:

```sh
newman run projects/spring-security-jwt/collections/completed.postman_collection.json \
  --environment /ruta/privada/completed.postman_environment.json \
  --timeout 30000 --timeout-request 10000 --timeout-script 5000
```

Este ejemplo educativo simplifica la gestión de claves y no debe tratarse como configuración lista para producción.

Consulta [`VERIFICATION_RESULTS.md`](VERIFICATION_RESULTS.md) para las identidades verificadas, resultados ejecutados, recuperación de la configuración de red y limpieza realizada.
