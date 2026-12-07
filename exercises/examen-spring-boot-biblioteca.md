# Examen práctico: API REST de una biblioteca

**Duración:** 4 horas.  
**Puntaje:** 20 puntos.  
**Modalidad:** desarrollo de una API desde cero.

## 1. Contexto y objetivo

La biblioteca **Página Abierta** necesita registrar lectores y libros, administrar préstamos y permitir que los lectores guarden libros favoritos.

Construye su backend con la arquitectura por capas trabajada en clase. Se evaluará el funcionamiento de la API, la persistencia de los datos y el cumplimiento de las reglas indicadas.

### Contenidos evaluados

- Spring Boot, Java 21 y Maven.
- Controladores REST, servicios e inyección por constructor.
- DTO de entrada y salida.
- Validaciones con Jakarta Validation y `@Valid`.
- Respuestas HTTP con `ResponseEntity`.
- Spring Data JPA y PostgreSQL.
- Identificadores `UUID`, restricciones de columnas y relaciones `@ManyToOne`, `@OneToMany` y `@ManyToMany` con `@JoinTable`.
- Métodos de repositorio y consultas con `@Query`.
- Consumo de una API externa con OpenFeign y mapeo de JSON.

## 2. Preparación y estructura

1. Crea un proyecto nuevo con **Java 21 y Maven**. Puedes usar Spring Initializr.
2. Incluye Spring Web, Spring Data JPA, PostgreSQL, Validation, Lombok y Spring Cloud OpenFeign.
3. Utiliza versiones de Spring Boot y Spring Cloud compatibles. Puedes consultar el proyecto de clase para la configuración de dependencias.
4. Crea la base de datos PostgreSQL `biblioteca` y configura su conexión.
5. Para este entorno local puedes usar `spring.jpa.hibernate.ddl-auto=update`.
6. Organiza el código en los paquetes `controller`, `service`, `repository`, `entity`, `dto` y `client`.
7. Usa inyección por constructor. Los controladores no deben acceder directamente a los repositorios.
8. Devuelve DTO, no entidades JPA, desde los endpoints.

No es necesario crear interfaces para los servicios ni utilizar herramientas adicionales de mapeo.

## 3. Modelo de datos

### `LectorEntity`

| Campo | Tipo | Condiciones |
| --- | --- | --- |
| `id` | `UUID` | Clave primaria generada automáticamente |
| `dni` | `String` | Obligatorio, único, longitud 8 |
| `nombre` | `String` | Obligatorio, máximo 60 caracteres |
| `email` | `String` | Obligatorio, único, máximo 100 caracteres |
| `prestamosActivos` | `int` | Inicialmente `0` |
| `prestamos` | `List<PrestamoEntity>` | Relación `@OneToMany`, inversa de `lector` |
| `favoritos` | `List<LibroEntity>` | Relación `@ManyToMany` mediante `lector_libro_favorito` |

### `LibroEntity`

Cada registro representa el único ejemplar disponible de un libro en esta biblioteca.

| Campo | Tipo | Condiciones |
| --- | --- | --- |
| `id` | `UUID` | Clave primaria generada automáticamente |
| `isbn` | `String` | Obligatorio, único, longitud 13 |
| `titulo` | `String` | Obligatorio, máximo 120 caracteres |

No es necesario agregar la colección inversa de favoritos en `LibroEntity`.

### `PrestamoEntity`

| Campo | Tipo | Condiciones |
| --- | --- | --- |
| `id` | `UUID` | Clave primaria generada automáticamente |
| `fechaPrestamo` | `java.sql.Date` | Fecha del servidor al registrar; obligatoria |
| `fechaLimite` | `java.sql.Date` | Obligatoria |
| `devuelto` | `boolean` | Inicialmente `false` |
| `lector` | `LectorEntity` | `@ManyToOne`, columna `lector_id`, obligatoria |
| `libro` | `LibroEntity` | `@ManyToOne`, columna `libro_id`, obligatoria |

La tabla intermedia de favoritos debe tener las columnas `lector_id` y `libro_id`.

## 4. DTO y validaciones

Implementa como mínimo:

| DTO | Campos |
| --- | --- |
| `LectorRequest` | `dni`, `nombre`, `email` |
| `LectorResponse` | `id`, `dni`, `nombre`, `email`, `prestamosActivos` |
| `LibroRequest` | `isbn`, `titulo` |
| `LibroResponse` | `id`, `isbn`, `titulo` |
| `PrestamoRequest` | `lectorId`, `libroId`, `fechaLimite` |
| `PrestamoResponse` | `id`, `lectorId`, `libroId`, `fechaPrestamo`, `fechaLimite`, `devuelto` |
| `LibroExternoResponse` | `titulo`, `numeroPaginas` |

Condiciones:

- Los textos obligatorios no pueden ser nulos, vacíos ni contener solamente espacios.
- El DNI debe contener exactamente 8 dígitos y el ISBN exactamente 13 dígitos. No se solicita comprobar sus dígitos de control.
- El correo debe tener formato válido y respetar el máximo de 100 caracteres.
- El nombre y el título deben respetar los máximos del modelo.
- Los identificadores y la fecha de `PrestamoRequest` no pueden ser nulos.
- Utiliza anotaciones de validación en los DTO y `@Valid` en los cuerpos de las peticiones.
- Antes de guardar, elimina espacios de los extremos de `nombre`, `email` y `titulo`. Guarda el correo en minúsculas.
- Comprueba los duplicados después de normalizar el correo.
- Las restricciones JPA deben ser coherentes con las validaciones del DTO.

No se exige un formato personalizado para los cuerpos de error. Puedes responder sin cuerpo en errores de negocio.

## 5. Endpoints y reglas

### A. Registrar lectores y libros

| Método | Ruta | Resultado correcto |
| --- | --- | --- |
| `POST` | `/api/v1/lectores` | `201` con `LectorResponse` |
| `GET` | `/api/v1/lectores/{id}` | `200` con `LectorResponse` |
| `POST` | `/api/v1/libros` | `201` con `LibroResponse` |

- Rechaza con `400` un lector con DNI o correo ya registrado.
- Rechaza con `400` un libro con ISBN ya registrado.
- Un lector nuevo debe tener `prestamosActivos = 0`.
- Buscar un lector inexistente debe responder `404`.
- La creación de libros es manual: **no depende de Open Library**.

### B. Crear préstamos

`POST /api/v1/prestamos`

Devuelve `201` con `PrestamoResponse` cuando se cumplan todas las condiciones:

1. El lector y el libro existen. Si alguno no existe, responde `404`.
2. La fecha límite es hoy o una fecha posterior. Si es anterior, responde `400`.
3. El lector tiene menos de **3 préstamos activos**. Si ya tiene 3, responde `400`.
4. El libro no tiene otro préstamo con `devuelto = false`, independientemente del lector. Si está prestado, responde `400`.
5. El nuevo préstamo queda con `devuelto = false`, fecha de préstamo del servidor y los dos registros asociados.
6. Incrementa en uno `prestamosActivos` del lector y persiste ambos cambios.

Compara **días**, no horas: una fecha límite igual a hoy debe aceptarse. Puedes convertir `java.sql.Date` a `LocalDate` para realizar esta comparación.

### C. Consultar préstamos

| Método | Ruta | Comportamiento |
| --- | --- | --- |
| `GET` | `/api/v1/prestamos` | `200` con todos los préstamos |
| `GET` | `/api/v1/prestamos/{id}` | `200` con el préstamo o `404` si no existe |
| `GET` | `/api/v1/lectores/{id}/prestamos` | `200` con los préstamos del lector o `404` si el lector no existe |

- Las listas sin resultados deben responder `200` con `[]`.
- La consulta por lector incluye préstamos activos y devueltos.
- Implementa la búsqueda de préstamos por lector usando **al menos una consulta `@Query`**, JPQL o SQL nativo, con parámetro explícito mediante `@Param`.

### D. Devolver un libro

`PATCH /api/v1/prestamos/{id}/devolucion`

- Si el préstamo no existe, responde `404`.
- Si ya fue devuelto, responde `400` y no modifiques el contador.
- En caso contrario, marca `devuelto = true`, reduce en uno los préstamos activos del lector y guarda ambos cambios.
- El contador no debe quedar negativo.
- Devuelve `200` con el préstamo actualizado.
- Después de la devolución, el libro debe poder prestarse otra vez y el lector debe recuperar un cupo.

### E. Cambiar la fecha límite

`PATCH /api/v1/prestamos/{id}/fecha-limite?nuevaFecha=AAAA-MM-DD`

- Recibe `nuevaFecha` mediante `@RequestParam`. Puedes recibirla como `java.sql.Date` con el formato indicado.
- Si el préstamo no existe, responde `404`.
- Si ya fue devuelto o la nueva fecha es anterior a hoy, responde `400`.
- Si es válida, actualiza la fecha y responde `200` con el préstamo actualizado.
- No cambies el contador ni el estado del préstamo.

### F. Libros favoritos

| Método | Ruta | Comportamiento |
| --- | --- | --- |
| `POST` | `/api/v1/lectores/{lectorId}/favoritos/{libroId}` | Agrega un favorito y responde `200` con la lista actualizada de `LibroResponse` |
| `GET` | `/api/v1/lectores/{lectorId}/favoritos` | Devuelve `200` con una lista de `LibroResponse` |

- Si alguno de los registros necesarios no existe, responde `404`.
- No dupliques una asociación existente. Agregar otra vez el mismo favorito responde `200` con la misma lista.
- Los favoritos deben persistirse en la tabla intermedia; no basta con una lista en memoria.
- Tener un libro como favorito no lo reserva ni modifica los préstamos activos.

### G. Consultar un catálogo externo con OpenFeign

`GET /api/v1/libros/consulta-externa?isbn=9780140328721`

Implementa un cliente Feign para consultar:

```text
GET https://openlibrary.org/isbn/{isbn}.json
```

El proveedor devuelve numerosos campos. Solo necesitas mapear:

| Campo del proveedor | Campo de tu DTO |
| --- | --- |
| `title` | `titulo` |
| `number_of_pages` | `numeroPaginas` |

Utiliza `@JsonAlias` o `@JsonProperty`. `numeroPaginas` debe ser `Integer`, ya que puede no estar presente en otros libros.

Para el ISBN de ejemplo, la respuesta esperada de tu API es:

```json
{
  "titulo": "Fantastic Mr. Fox",
  "numeroPaginas": 96
}
```

Requisitos:

- Habilita los clientes Feign y declara el cliente con `@FeignClient`.
- El controlador debe llamar a un servicio y este al cliente Feign.
- Devuelve `200` con el DTO mapeado, no un texto fijo ni una respuesta escrita manualmente.
- Este endpoint solo consulta: no debe guardar libros ni modificar préstamos.
- No requiere token.
- El ISBN debe cumplir el formato de 13 dígitos; si no lo cumple, devuelve `400` antes de llamar al proveedor.

**Límite de la evaluación:** se utilizará el ISBN de ejemplo con el proveedor disponible. No se solicita manejar ISBN inexistentes, errores del proveedor, reintentos ni tiempos de espera. Si Open Library no está disponible durante el examen, comunica el problema al docente; la evaluación de este apartado se completará cuando el servicio esté disponible, sin exigir manejo de excepciones.

## 6. Ejemplos de entrada

### Registrar un lector

`POST /api/v1/lectores`

```json
{
  "dni": "12345678",
  "nombre": "  Ana Torres  ",
  "email": "ANA@EJEMPLO.COM"
}
```

Debe persistir el nombre `Ana Torres` y el correo `ana@ejemplo.com`.

### Registrar un libro

`POST /api/v1/libros`

```json
{
  "isbn": "9780140328721",
  "titulo": "Fantastic Mr. Fox"
}
```

### Registrar un préstamo

`POST /api/v1/prestamos`

```json
{
  "lectorId": "ec773a69-7f88-42bf-9ab4-afd2fb31b688",
  "libroId": "8861bf54-729e-4411-982a-bd02afdfcba1",
  "fechaLimite": "2026-12-20"
}
```

Sustituye los UUID por identificadores reales de tu aplicación y usa una fecha válida respecto del día del examen. Los identificadores, los contadores, la fecha de préstamo y el estado inicial los determina el servidor, no el cliente.

## 7. Rúbrica — 20 puntos

| Criterio | Puntos | Distribución |
| --- | --- | --- |
| Configuración y arquitectura | 2 | Arranque y conexión PostgreSQL: 1. Capas, inyección por constructor y uso de DTO: 1 |
| Modelo JPA | 3 | Entidades, UUID y restricciones: 1. Relaciones de préstamos: 1. Relación muchos a muchos y tabla intermedia: 1 |
| Lectores y libros | 3 | Registro de lector y normalización: 1. Registro de libro: 1. Consulta de lector y control de duplicados: 1 |
| Validaciones y respuestas HTTP | 2 | DTO con validaciones y `@Valid`: 1. Códigos HTTP según el enunciado, sin manejo personalizado de excepciones: 1 |
| Operaciones de préstamos | 4 | Creación con límite, disponibilidad y fechas: 2. Devolución y contador: 1. Cambio de fecha: 1 |
| Consultas de préstamos | 2 | Listado y búsqueda por ID: 1. Filtro por lector con `@Query`: 1 |
| Favoritos | 2 | Asociación persistida sin duplicados: 1. Consulta mediante DTO y control de registros inexistentes: 1 |
| OpenFeign | 2 | Cliente habilitado y consumo real desde el servicio: 1. Mapeo JSON, validación del ISBN y respuesta: 1 |
| **Total** | **20** | |

Se otorga puntaje parcial por los comportamientos implementados. Una API que no arranque podrá recibir puntaje por código verificable, pero no por comportamientos que no puedan demostrarse.

No se añaden puntos por funcionalidades fuera del alcance.

## 8. Distribución sugerida del tiempo

| Actividad | Minutos |
| --- | --- |
| Crear el proyecto y configurar PostgreSQL | 20 |
| Entidades, relaciones y repositorios | 35 |
| DTO, validaciones y endpoints de lectores/libros | 45 |
| Operaciones de préstamos | 70 |
| Consultas de préstamos | 25 |
| Favoritos | 20 |
| OpenFeign | 15 |
| Preparar la entrega | 10 |
| **Total** | **240** |

## 9. Entrega

Entrega una carpeta comprimida o un repositorio que contenga:

- Código fuente y `pom.xml`.
- Maven Wrapper.
- Configuración de conexión usando variables de entorno para usuario y contraseña, sin credenciales reales.
- Un `README.md` breve con requisitos, creación de la base `biblioteca`, variables necesarias, comando de ejecución y tabla de endpoints.

No incluyas `target/`, archivos del IDE, contraseñas, tokens ni datos personales reales. Usa datos ficticios.

El docente proporcionará PostgreSQL y acceso a internet antes del inicio. Se permite consultar los apuntes y el proyecto de clase como referencia; la solución debe construirse en un proyecto nuevo.

Las operaciones se evaluarán de forma secuencial con peticiones de formato válido. No se exige resolver solicitudes simultáneas, personalizar errores de JSON/UUID/fecha inválidos ni implementar transacciones no trabajadas en clase.
