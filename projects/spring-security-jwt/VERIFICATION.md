# Instrucciones de verificación (coordinación)

## Estado de etapas

- Referencia independiente: PASS, colección completada final con 15 solicitudes y 16 aserciones.
- Baseline independiente: PASS después de la reparación de documentación, colección de prerrequisitos con 4 solicitudes y 4 aserciones; el baseline congelado tiene identidad `de5bd5a06cd6085ef82894d961c87f2754928684c9717d05793926e2ff87fa35`.
- Guía docente: `teacher/TEACHER_GUIDE.md`, escrita para transformar una copia del baseline congelado.
- Reconstrucción independiente: PASS reconciliado con evidencia en el primer intento Codex headless aislado. Build, arranque y 16 comprobaciones documentadas pasaron. La réplica pasó además la misma colección completa: 15 solicitudes/16 aserciones, salida 0, sin fallos.
- Revisión final: sin hallazgos materiales pendientes. Tema listo para clase dentro del alcance acordado, no como configuración de producción.

## Referencia completa

- La referencia está en `solution/`; la colección v2.1 está en `collections/completed.postman_collection.json` (15 solicitudes, 16 `pm.test`).
- Usa una base PostgreSQL desechable vacía: la tabla de productos solo se inicializa cuando no contiene filas, y las tablas Hibernate usan `ddl-auto=update`.
- Requiere Java 21, PostgreSQL desechable y las variables `DB_URL`, `DB_USERNAME`, `DB_PASSWORD`, `JWT_SECRET_B64`, `DEMO_PASSWORD`. El servidor usa `SERVER_PORT` (predeterminado 8080).
- Construir: `cd projects/spring-security-jwt/solution && ./mvnw clean package`.
- Ejecutar: `./mvnw spring-boot:run`.
- Instalar exactamente Newman 6.2.1: `npm install --global newman@6.2.1`.
- Desde la raíz del repositorio, ejecutar Newman con un entorno privado que define `baseUrl`, `username`, `password`, `jwtSecretB64`: `newman run projects/spring-security-jwt/collections/completed.postman_collection.json --environment /ruta/privada/completed.postman_environment.json --timeout 30000 --timeout-request 10000 --timeout-script 5000`.
- Los límites son 30 segundos totales, 10 segundos por solicitud y 5 segundos por script. No guardar ni imprimir credenciales, tokens o informes Newman en el repositorio.
- La colección debe terminar sin fallos; no se deben cambiar las aserciones para adaptarlas a una implementación incorrecta.

El alcance es login con BCrypt y JWT HS256, recursos de productos protegidos y lectura solamente. No hay autorización basada en roles/permisos, renovación, revocación, logout ni registro. La clave compartida HS256 exige proteger la misma clave para quien emite y valida; esta es una configuración didáctica, no lista para producción.

## Baseline de prerrequisitos

- El baseline vive en `baseline/`; conserva la entidad, repositorio, siembra y API GET de productos con PostgreSQL. Omite login, usuarios, BCrypt, JWT y dependencias/configuración de Spring Security.
- La colección v2.1 separada está en `collections/baseline.postman_collection.json`: 4 solicitudes nombradas y 4 aserciones `pm.test` para listado, producto 2, ID inexistente y lectura repetida.
- Usa una base PostgreSQL dedicada y vacía, separada de la referencia. Cada estudiante/copia requiere su propia base y credenciales asignadas por el administrador. Las credenciales de verificación son privadas; no copiarlas a este documento o al repositorio.
- Construir desde `projects/spring-security-jwt/baseline`: `./mvnw clean package -DskipTests`. Ejecutar con `./mvnw spring-boot:run` y las variables `DB_URL`, `DB_USERNAME`, `DB_PASSWORD`, `SERVER_PORT` (predeterminado 8080).
- La verificación independiente del baseline reparado pasó con esta colección: 4 solicitudes, 4 aserciones, sin errores ni fallos. Para la repetibilidad, el orden de solicitudes es fijo y la lista no modifica filas.

## Guía y reconstrucción

- Lee `teacher/TEACHER_GUIDE.md` para los pasos, archivos completos, comandos, preparación segura del entorno y comprobaciones manuales.
- La guía usa únicamente una copia del baseline congelado. La solución y la colección completa no son entradas del reconstruidor.
- Preflight del autor, revisión final v2: se extrajo el snapshot congelado final y se aplicaron sus nueve bloques completos; `./mvnw -B -ntp clean package -DskipTests` terminó con salida 0. La allowlist copió exactamente los once archivos, con hashes y modos iguales al manifiesto, sin `target/`. Con `BASE_URL` deliberadamente apuntando a `127.0.0.1:1`, el bloque manual ignoró esa variable y usó el puerto propio 18083: bash y zsh terminaron con salida 0 y 16 comprobaciones cada uno. La prueba de fallo, con `expiresIn == 901` solo en memoria, terminó con salida 1 bajo ambos shells; cada trampa conservó el log privado e indicó su ruta, detuvo el proceso propio y liberó el puerto. Se retiraron los logs temporales tras confirmar el resultado; no quedó listener en 18083. Evidencia privada v2: `teacher-guide-final-v2-build.log`, `teacher-guide-final-v2-build-exit.txt`, `teacher-guide-final-v2-allowlist-check.txt` y los resúmenes `teacher-guide-final-v2-{bash,zsh}-{success,failure}-summary.txt`. Son pruebas del autor, no reconstrucción independiente.
- Se reparó el runner y se integró Codex CLI 0.172.0 headless. Pasaron 20 pruebas de infraestructura y el smoke del modo de aislamiento por contenedor. El intento `jwt-codex-001` usó baseline y guía congelados, instrucciones operativas sin solución y PostgreSQL temporal propio.
- El modo de sandbox Linux anidado no funciona en este Docker; se seleccionó explícitamente el modo donde el contenedor es la frontera de aislamiento, sin privilegios adicionales, acceso al checkout, historial, puertos del host ni red externa directa. Las credenciales mínimas se entregaron por stdin a un archivo temporal privado; no se montó la configuración del anfitrión. La autenticación real funcionó y Codex terminó con salida 0.
- Codex conservó en su historial fallos iniciales de descarga y resolución de dependencias, recuperados configurando el proxy para wget y Maven. El adaptador original confundía ese historial con un fallo de la verificación final: el wrapper terminó con salida 1 y `ENVIRONMENT_BLOCKED`. Esos registros se conservan sin cambios. Una evaluación separada liga sus hashes, los eventos reales de ejecución, la comparación de archivos y la API independiente; no se afirma que el wrapper original terminara con salida 0.
- La corrección del adaptador conserva los fallos históricos y exige hallazgos de recuperación explícitos, junto con verificaciones terminales exitosas; no acepta una comprobación final fallida ni evidencia vacía. No se cambiaron la guía, la aplicación ni las aserciones Postman.
- El coordinador comprobó los 17 archivos reconstruidos: coinciden exactamente con los nueve bloques de archivos de la guía y los ocho archivos no modificados del baseline. Un build adicional de la réplica terminó con salida 0 y su arranque se verificó por separado.
- `api-verifier` ejecutó la colección completa congelada contra la réplica con una base nueva y credenciales/clave nuevas: 15 solicitudes, 16 aserciones, salida 0, ningún error, fallo, skip o elemento deshabilitado. Coincide el hash de colección con el de la referencia.
- Se retiraron los procesos y recursos desechables propios, incluida la copia temporal de autenticación. El contenedor PostgreSQL preexistente y los datos ajenos se conservaron.
