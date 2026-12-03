# Estado de verificación

**Estado global: LISTO PARA CLASE dentro del alcance educativo acordado.**

La referencia, el baseline y la réplica reconstruida por Codex headless pasaron compilación, arranque y comportamiento. La guía se reconstruyó en un entorno aislado y la réplica pasó la misma colección completa que la referencia. No se ha publicado este proyecto. La configuración sigue siendo didáctica, no lista para producción.

## Evidencia ejecutada

| Artefacto | Compilación | Arranque | Verificación independiente de API |
|---|---|---|---|
| `solution/` | PASS, salida 0 | PASS | PASS: 15 solicitudes y 16 bloques `pm.test`; cero fallos |
| `baseline/` | PASS, salida 0 | PASS | PASS: 4 solicitudes y 4 bloques `pm.test`; cero fallos |
| Guía docente, preflight del autor | PASS, salida 0 | PASS en Bash y zsh | Complementario a la reconstrucción independiente |
| Réplica aislada | PASS; build del agente y build adicional del coordinador, salida 0 | PASS | PASS: 15 solicitudes y 16 bloques `pm.test`; cero fallos |

Cada bloque `pm.test` puede contener varias comprobaciones de estado y contenido. No hubo solicitudes deshabilitadas, comprobaciones omitidas ni errores de solicitud. No se generaron pruebas JUnit.

Versiones ejecutadas: Java 21, Maven Wrapper 3.9.11, Spring Boot 4.1.2, PostgreSQL 16, Node.js 24.19.0 y Newman 6.2.1.

La revisión final de los artefactos y la reconciliación del reporte no dejaron hallazgos materiales pendientes. La decisión usa evidencia ejecutada y cotejada por el coordinador, no solo la declaración PASS del agente.

Desde cada aplicación se ejecutó:

```sh
./mvnw clean package -DskipTests
./mvnw spring-boot:run
```

`-DskipTests` no significa que se ejecutaran pruebas unitarias: no hay una suite de pruebas de aplicación. La verificación de comportamiento se realizó por separado con Newman.

Las aplicaciones usaron bases desechables diferentes dentro del contenedor PostgreSQL existente. Las comprobaciones de productos fueron de solo lectura. Las credenciales, claves, tokens, registros de arranque e informes Newman permanecen fuera del repositorio, en almacenamiento privado.

## Identidades verificadas

| Artefacto | SHA-256 |
|---|---|
| Colección completa | `aebb34d0d22ae6f50043ab0b5f2d5ba7e69319d8f85e73ac8d0c4e40f262f506` |
| Colección del baseline | `59da8d6fa9a15247263c0371e36f5b1c1a99fb01388bdd7d4810c7251825210f` |
| Manifiesto de fuente de la referencia | `74dcf1ae114f61630437cb167f58caa547a31ee17b7bb51f58c701e2a2e96c56` |
| Manifiesto del baseline congelado | `de5bd5a06cd6085ef82894d961c87f2754928684c9717d05793926e2ff87fa35` |
| Guía docente final | `6233b9829ff7cfc7ab465f8a1a1c8f780ba0333e8c77c76850307c734020b3ad` |
| Manifiesto de fuente de la réplica | `4826a8a55bb110925883df3b982e3b101409f6cf3951bb10f6d8c48a657c1d95` |

Los manifiestos privados registran ruta relativa, hash de contenido y permisos de cada archivo fuente; excluyen `target/`. El baseline congelado contiene 11 archivos y dispone de una copia privada inmutable que conserva sus permisos.

## Comandos de verificación de API

Se usaron archivos de entorno privados para evitar colocar contraseñas y claves en argumentos de proceso. Desde la raíz del repositorio, la forma de los comandos ejecutados fue:

```sh
newman run projects/spring-security-jwt/collections/completed.postman_collection.json \
  -e /ruta/privada/completed.postman_environment.json \
  --timeout-request 10000 --timeout-script 10000 --timeout 120000 \
  --reporters cli,json \
  --reporter-json-export /ruta/privada/reference-independent-api-final/newman.json

newman run projects/spring-security-jwt/collections/baseline.postman_collection.json \
  --env-var baseUrl=http://127.0.0.1:18082 \
  --timeout-request 10000 --timeout-script 10000 --timeout 120000 \
  --reporters cli,json \
  --reporter-json-export /ruta/privada/baseline-independent-api-final/newman.json
```

Los informes privados `reference-independent-api-final/result.json`, `baseline-independent-api-final/result.json` y `replica-independent-api/result.json` registran versiones, hashes, salida 0, estados HTTP y totales. Las rutas de ejemplo anteriores no contienen credenciales reales.

Para la réplica se ejecutó la misma colección completa y los mismos timeouts con otro entorno privado (`replica.postman_environment.json`), URL `http://127.0.0.1:18084` y datos equivalentes nuevos. El verificador confirmó exactamente el mismo hash de colección que en la referencia. No se reutilizaron tokens ni filas de la referencia.

## Correcciones y límites

- La referencia corrigió el manejo del despacho de errores para conservar el 404 de un producto inexistente.
- La primera colección independiente pasó, pero una revisión detectó que modificar el último carácter de una firma Base64URL podía no cambiar sus bytes. Se corrigió la comprobación para modificar el primer carácter de la firma y se repitió la colección completa: PASS. El hash de la tabla corresponde a esta revisión final.
- El README del baseline se corrigió para describir bases dedicadas por estudiante, sin exigir una base temporal concreta del anfitrión. Se recompiló, reinició, verificó y congeló de nuevo; la tabla identifica esta revisión final.
- Se realizaron dos rondas independientes de verificación de la referencia y dos del baseline.
- No hay roles, registro, refresh tokens, revocación ni cierre de sesión. La configuración es didáctica, no una solución lista para producción.

## Guía: preflight del autor, no reconstrucción independiente

`teacher/TEACHER_GUIDE.md` deja ocho archivos del baseline sin cambios, modifica tres y agrega seis archivos Java. Incluye los nueve archivos completos que cambian o se crean.

En una copia privada nueva del snapshot final se aplicaron únicamente esos nueve bloques completos. `./mvnw -B -ntp clean package -DskipTests` terminó con salida 0. La preparación local también confirmó que la copia por allowlist contiene exactamente los once archivos del baseline, con el mismo contenido y permisos, sin `target/`.

El bloque manual de la guía final se ejecutó tanto con Bash como con zsh:

| Shell | Comprobaciones normales | Fallo deliberado, solo en memoria | Limpieza |
|---|---|---|---|
| Bash | 16 comprobaciones; salida 0 | Salida 1 | Proceso propio detenido y puerto liberado |
| zsh | 16 comprobaciones; salida 0 | Salida 1 | Proceso propio detenido y puerto liberado |

El fallo deliberado cambió únicamente en el comando temporal la duración esperada de 900 a 901; no modificó la guía final, la aplicación ni las colecciones. Confirmó la propagación del fallo y la conservación del log privado; ese log temporal se retiró tras registrar la evidencia. Se definió además un `BASE_URL` inalcanzable para comprobar que el bloque lo ignora y usa exclusivamente su servidor local.

Estas ejecuciones son preflight del autor. **No son una reconstrucción independiente ni una réplica aislada verificada.**

El coordinador comprobó directamente los informes privados, hashes, permisos y ausencia de los secretos reales en los archivos entregados. El revisor final comprobó los artefactos fuente; sus permisos no permitían leer esos informes privados.

## Reconstrucción independiente y reconciliación del reporte

**Un intento: `jwt-codex-001`. Reconstrucción y API independiente: PASS corroborado.**

Se ejecutó Codex CLI 0.172.0 con `codex exec --ephemeral --ignore-user-config`, sin reanudar sesiones ni transmitir conversaciones anteriores. Usó los once archivos del baseline congelado y la guía final. La colección completa y la solución no formaron parte de las entradas.

Se repararon los defectos iniciales del runner (`smoke --image` y orden de inicialización del modelo) y se añadió reporte estructurado, retroalimentación clasificada, preservación del wrapper ejecutable y limpieza por propiedad de recursos. Pasaron 20 pruebas de infraestructura.

El sandbox Linux anidado no está disponible en este Docker. Se seleccionó expresamente el modo donde el contenedor es la frontera de aislamiento; no se concedieron privilegios adicionales. Antes de la ejecución se comprobó con smoke real: usuario no root, capacidades eliminadas, raíz de solo lectura, workspace propio con modos conservados, guía de solo lectura, credencial falsa 0600, ausencia de mounts del checkout/socket/puertos del host, bloqueo de rutas directas públicas/privadas y proxy restringido a destinos aprobados. También se inspecciona la configuración del contenedor real antes de iniciar el agente.

Codex reconoció el payload mínimo de autenticación de ChatGPT y la autenticación real ante el proveedor funcionó. En el intento se entregó por stdin a un archivo privado en memoria, sin montar credenciales, configuración o historial del anfitrión. El proceso headless terminó con salida 0.

El intento usó PostgreSQL 16 propio y desechable dentro de la red aislada. La configuración del daemon Docker y el acceso del agente a la autenticación seleccionada son fronteras de confianza explícitas.

El coordinador comprobó los eventos reales de ejecución: build exitoso, bloque documentado de comportamiento con 16 comprobaciones y salida 0, y reintentos de los tres checkpoints con `BUILD SUCCESS`. Comparó además todos los archivos reconstruidos con la guía y baseline: los 17 archivos coincidieron, sin implementaciones adicionales ni diferencias.

**Advertencia de trazabilidad:** el wrapper original terminó con salida **1** y clasificó el resultado como `ENVIRONMENT_BLOCKED`, aunque Codex terminó con salida 0 y sus comprobaciones finales pasaron. Su adaptador exigía salida 0 en todos los comandos históricos, incluidos fallos iniciales de descarga resueltos después mediante la configuración temporal del proxy.

El reporte y logs originales se conservaron sin modificaciones. Se corrigió únicamente la interpretación del historial: las verificaciones terminales deben pasar, los fallos previos deben conservarse y su recuperación debe explicarse. Una evaluación separada (`attempt-codex-001/coordinator-evaluation.json`) vincula hashes de los originales, revisión del adaptador, eventos reales, comparación de archivos y verificación API independiente. No se ocultaron fallos, no se cambiaron códigos de salida históricos, no se relajaron aserciones API y no se modificó la guía.

La revisión determinó que no correspondía repetir una reconstrucción correcta por este defecto de clasificación. Después de la reconstrucción, el coordinador volvió a compilar y arrancó la réplica contra una base dedicada nueva. El verificador independiente confirmó 15 solicitudes y 16 aserciones exitosas con la colección completa congelada. La revisión final permitió aplicar el gate de preparación docente.

## Limpieza realizada

Se detuvieron únicamente los procesos creados para verificar referencia, baseline y preflight. Los puertos 18081, 18082 y 18083 quedaron libres. Se retiraron las tres bases desechables y la cuenta temporal creadas para esas verificaciones, comprobando antes su propiedad y que no tuvieran conexiones activas.

El contenedor PostgreSQL existente sigue en ejecución. No se modificaron ni eliminaron bases preexistentes. Para ejecutar una copia nueva, configura una nueva base dedicada y sus credenciales siguiendo su README. Los snapshots e informes históricos privados no son configuración activa para volver a arrancar.

También se ejecutó `./mvnw -B -ntp clean` en ambas aplicaciones, con salida 0, para retirar los resultados de compilación. El `.gitignore` local del tema excluye futuros `target/` y metadatos del IDE; no se eliminaron configuraciones del IDE.

El runner retiró sus contenedores, redes y volúmenes propios al terminar. También se detuvo el proceso de verificación adicional de la réplica y se retiraron únicamente su base y cuenta nuevas. La copia temporal seleccionada de autenticación se eliminó; el archivo original del anfitrión no se modificó. La imagen probada del runner se conserva para reutilización; la imagen anterior de desarrollo se retiró.
