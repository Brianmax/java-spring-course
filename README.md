# Curso de Java · Tecsup

Sitio estático para que los estudiantes consulten las diapositivas y los proyectos del curso.

## Estructura

- `index.html`: página de inicio.
- `lessons/`: catálogo y archivos de las lecciones.
- `exercises/`: catálogo por temas con ejercicios locales y enlaces a los enunciados de [Brianmax/javaG7](https://github.com/Brianmax/javaG7/tree/main/ejercicios).
- `projects/`: catálogo de proyectos del curso.
- `assets/styles.css`: fuente de Tailwind y estilos compartidos de las páginas del sitio.
- `assets/tailwind.css`: CSS compilado y versionado para GitHub Pages y uso local sin conexión.
- `assets/project-code.styles.css`: fuente de los estilos del visor de proyectos, importada por Tailwind.

Las diapositivas se pueden abrir directamente desde el repositorio en un navegador. Las tres lecciones usan CSS compilado en `assets/decks/`; conserva la carpeta `assets/` al abrirlas sin conexión.

## Estilos

La migración usa Tailwind CSS 4 sin Preflight para conservar los estilos existentes. Después de cambiar `assets/styles.css`, un archivo `assets/decks/*.styles.css` o las clases Tailwind del HTML, ejecuta `npm ci` (la primera vez) y `npm run build:css`; incluye `assets/tailwind.css` y los archivos compilados `assets/decks/*.css` en el commit. `npm run check:css` comprueba que el CSS versionado coincide con las fuentes. Mantener el CSS compilado en el repositorio permite abrir las páginas directamente desde el sistema de archivos sin Node ni conexión. Las reglas especiales de diagramas y presentación aún se mantienen como CSS fuente dentro del pipeline de Tailwind.

El [temario de Programación Orientada a Objetos en Java](docs/temario-poo-java.md) organiza el aprendizaje en 16 unidades, desde los fundamentos hasta diseño, patrones y pruebas, con ejemplos y ejercicios por nivel.

La presentación [Programación orientada a objetos en Java](lessons/java-poo.html) desarrolla ese recorrido en tres niveles. Se puede abrir sin conexión y navegar con las flechas, el menú de temas, `Home`/`End` y `F` para pantalla completa.

## Agregar contenido

Para crear un proyecto inicial para estudiantes, usa la skill `java-student-project` (en OpenCode: `@java-student-project`). Entrega la configuración, dependencias, inicializador y README técnico de ejecución, sin resolver el tema ni generar instrucciones de ejercicios o pruebas. La [skill canónica](.pi/skills/java-student-project/SKILL.md) conserva estos criterios; `java-teaching-project` queda para implementaciones completas o soluciones del instructor solicitadas explícitamente.

Para solicitar solo la guía de solución del docente, usa `java-teacher-guide` (en OpenCode: `@java-teacher-guide`). La [skill canónica](.pi/skills/java-teacher-guide/SKILL.md) exige rutas y contenido completo de cada archivo creado o modificado, sin alterar el starter. Después de escribirla, un agente `guide-only-rebuilder` nuevo debe reconstruir el proyecto usando únicamente la guía y una copia limpia del baseline de estudiantes. Si falla por la guía, se corrige y se repite desde cero con otro agente, hasta tres intentos. La verificación requiere un entorno realmente aislado y comprobar compilación, arranque y comportamiento; configurar el agente no crea ese entorno. Si falta, se informa como bloqueada, no como exitosa.

Para preparar un tema completo para clase, usa `java-teaching-project`: alcance → planificación → implementación de referencia → colección Postman JSON y verificación → baseline funcional sin el tema nuevo → guía docente → reconstrucción aislada usando solo baseline y guía → verificación de la réplica y revisión final. El agente `api-verifier` ejecuta las colecciones; si falla una implementación se corrige antes de avanzar. El baseline conserva la aplicación previa: para JWT, una API de negocio operativa sin la seguridad que se implementará en clase. No se generan pruebas JUnit ni consignas para estudiantes por defecto. Solo se considera listo para enseñar cuando referencia, baseline y réplica funcionan con evidencia de ejecución.

Para publicar una lección, agrega su archivo HTML en `lessons/` y enlázalo desde `lessons/index.html` y la página de inicio. Para publicar un proyecto, agrega una página o carpeta dentro de `projects/` y enlázala desde `projects/index.html`.

Para agregar una colección de ejercicios, añade una tarjeta en `exercises/index.html` con su tema, descripción y enlace al enunciado. Puede enlazar al original en GitHub o a una página HTML local dentro de `exercises/`, con atribución si adapta otro material.

La colección [Ejercicios de POO](exercises/poo.md) conserva los once temas de Brianmax/javaG7 en un documento Markdown corregido, con reglas de negocio explícitas y casos de comprobación. Los [ejercicios adicionales](exercises/poo-practica.md) ofrecen once retos más para practicar conceptos similares en otros contextos. La [página para el curso](exercises/poo.html) presenta el primer conjunto en el formato del sitio.

Para crear o mejorar una diapositiva con Pi, inicia el flujo con `/crear-diapositiva <tema o cambio>`. El agente principal define primero el objetivo, el lugar de la diapositiva en la lección, el contenido, la composición y cómo evaluar la claridad. Después asigna el HTML a `slide-implementer` y, para cambios sustanciales, solicita a `slide-reviewer` una revisión de solo lectura. En Codex se sigue el mismo proceso con la skill `java-course-slide-generator` y los roles del proyecto en `.codex/agents/`.

El coordinador usa GPT-6 Astra con razonamiento alto en Codex; los roles de implementación y revisión usan GPT-6 Luna. Pi usa el mismo modelo menor para esos roles y requiere confiar el proyecto para cargar sus agentes y extensiones locales. Un solo agente escribe cada presentación HTML para evitar conflictos.

La [skill canónica](.pi/skills/java-course-slide-generator/SKILL.md) distingue entre crear, ampliar, rediseñar, corregir texto y revisar sin editar. Carga las referencias según la tarea y permite trabajar secuencialmente si el host no ofrece delegación. La [guía de evaluación](.pi/skills/java-course-slide-generator/evals/README.md) incluye casos de prueba, comandos para comprobar el validador y una prueba opcional de navegador para la plantilla HTML. Una validación estática no sustituye la revisión visual o pedagógica.

En OpenCode V2, `.opencode/` expone la misma skill, los subagentes `slide-implementer` y `slide-reviewer`, y el comando `/crear-diapositiva <tema o cambio>`. Los agentes heredan el modelo de la sesión; el revisor solo puede leer y buscar archivos o cargar la skill. También puedes solicitar la skill con `@java-course-slide-generator`. No se duplica el contenido canónico ni se necesita configurar una ruta adicional de skills.

## Publicación

Cada push a `main` ejecuta `.github/workflows/pages.yml`. El workflow instala las dependencias de Node y verifica que `assets/tailwind.css` esté actualizado. Luego usa Python 3 para construir `_site/`, regenerar el código del visor y los ZIP de los proyectos, y desplegar el resultado en GitHub Pages. La fuente de Pages debe estar configurada como **GitHub Actions**.

Para publicar cambios de Java, basta con guardar los archivos fuente, crear un commit y hacer push. Espera a que **Publish course site** finalice y recarga la página. Consulta [la guía de proyectos](projects/README.md) para los comandos de actualización y generación local.
