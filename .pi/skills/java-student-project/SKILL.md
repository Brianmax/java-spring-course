---
name: java-student-project
description: Creates runnable Java and Spring student baselines that preserve prerequisite application behavior but omit the new class topic. Includes dependencies, startup configuration, and a technical README, without exercise instructions, completed topic implementation, or generated tests. A baseline may be a working API, not an empty scaffold. Use java-teaching-project for the full reference-to-baseline-to-guide workflow.
---

# Java Student Project

Prepare the starting point students need to implement a new topic, not its finished solution.

**A baseline is the working prerequisite application without the topic being taught.** For JWT, it can include the complete business API and persistence but no token issuance, token validation, or agreed authorization features. Empty modules are appropriate only when their implementation is itself the lesson, as in an initial architecture exercise.

## Confirmed course defaults

- Deliver a **student starter**, not a completed implementation or an instructor solution.
- The starter must **build and start**, with required dependencies and configuration already supplied.
- Include only a technical README for setup and startup; do not generate student exercise instructions or task briefs.
- **Do not add tests.** Do not generate test classes, `src/test` folders, acceptance suites, smoke-test files, API-check scripts, or test fixtures.
- Keep the topic's business logic and learning implementation for students to write.
- Preserve all agreed prerequisite functionality. Do not remove unrelated controllers, services, domain models, or persistence just to make the starter look empty.
- These defaults apply to future student-project requests unless the user explicitly changes them.

## Choose the correct workflow

- Use this skill for a new project **for students**, a starting point, an exercise scaffold, or a project to begin implementing a topic.
- Use `java-teaching-project` for the full teaching-topic workflow: verify the reference first, create/verify this baseline second, then write the teacher guide and reconstruct independently. Starter-only requests do not automatically authorize that full workflow.
- Use `java-teacher-guide` when the user explicitly requests only the teacher's step-by-step solution guide. It preserves the starter and requires independent reconstruction from the guide and clean student baseline; do not apply complete-project deliverables to that guide-only request.
- If the user requests both, keep the student starter and the completed solution in separate directories. Do not place solution code in the student starter.
- A narrowly requested configuration-only scaffold is an exception to the runnable default: respect a specific request for no source folders or initializer, and clearly state that it cannot start yet.
- For a small amendment to an existing starter, change only what was requested; do not regenerate the whole project or add unrelated deliverables.

## Scope before creating files

1. Read `AGENTS.md`, `projects/README.md`, and nearby projects. Preserve existing and uncommitted work.
2. Identify the topic, project name, student outcome, required technologies, and the boundary between supplied setup and student implementation.
   Explicitly list the prerequisite features to retain and the topic-specific code to omit. When this is a stage of `java-teaching-project`, use its verified reference and approved baseline boundary; do not start baseline creation before reference verification passes.
3. Reuse information already given. Load `grill-me` only when a consequential decision remains unresolved; ask focused questions, not a full interview for every starter.
4. Ask about required external services or unavailable connection details rather than inventing a working environment.
5. Summarize assumptions and the intended starter layout before editing. Respect explicit approval gates; otherwise proceed when the user has asked for creation and the scope is clear.

Do not silently expand a classroom exercise into production architecture, add an instructor solution, or treat preparation as authorization to publish.

## What to provide

Place the starter under `projects/<requested-name>/`, following the repository's conventions.

### Build and dependencies

- Provide all build files and the wrapper needed to import, resolve dependencies, compile, and package.
- Include dependencies needed for the stated exercise; do not include unrelated frameworks or SDKs.
- Do not leave dependencies that activate missing or unwanted behavior at startup. For example, defer an auto-securing Spring Security dependency to the guide if including it would secure the JWT baseline prematurely; document that dependency change in the guide.
- Add testing-library dependencies only when needed for the topic or explicitly requested. Dependencies are not permission to generate tests.
- Follow the course's approved versions and known IDE compatibility. At the time this skill was created, the working baseline was Java 21 and Maven 3.9.11; verify current repository conventions before choosing versions.
- Avoid the known IntelliJ importer issue with Maven 3.10.0 unless compatibility has since been verified. Do not silently upgrade Spring Boot or other frameworks.

### Minimal runnable infrastructure

- For Spring Boot, include the `@SpringBootApplication` initializer and its `main` method.
- Configure executable packaging so the built application can actually start; do not leave `repackage` disabled when an initializer exists.
- Include the minimal properties and supporting configuration required by the selected dependencies.
- Keep configuration simple: one `application.properties` by default, without profiles, alternative runtime storage providers, or Docker Compose unless requested.
- Use PostgreSQL when the lesson requires relational persistence and that is the agreed course setup. Do not add an in-memory runtime fallback merely to hide missing database configuration.
- Document local-development defaults and support environment overrides for connection settings. Never embed real secrets.
- Do not create containers, databases, schemas, sample records, or external-service accounts without authorization. Avoid modifying existing data during startup verification.
- If no endpoints have been implemented, explain that a running server returning HTTP 404 at `/` is expected.

### Architecture and implementation boundary

- Use only the structure required by the topic. Do not make every exercise a three-module hexagonal project.
- When hexagonal architecture is the topic, configure `domain`, `application`, and `infrastructure` with dependency direction `infrastructure → application → domain`.
- Keep Spring, JPA, HTTP, and external SDK dependencies out of the production dependencies of the inner modules.
- Leave learner-owned modules empty except for their build files when no supplied code is needed there. Do not create speculative package trees, interfaces, TODO classes, or example domain models.
- Supply the agreed prerequisite application plus startup/environment boilerplate. Leave only the topic-specific implementation to students. Controllers, business rules, entities, or adapters already needed for prerequisite behavior should remain; omit them only when implementing those parts is the lesson.
- Do not provide a completed solution disguised as sample code, an extensive implementation guide, commented-out answers, or already-implemented TODOs.

## Technical documentation

Write documentation in the course's language, normally Spanish, using actual commands and paths.

Include **`README.md`** with prerequisites, versions, project/module overview, dependency resolution and build commands, IntelliJ import and launch instructions, service setup/connection requirements, expected startup behavior, and common configuration problems.

Do not generate `EXERCISE.md`, student task instructions, learning activities, implementation steps, or acceptance criteria for students by default. Keep the README focused on technical setup rather than an exercise assignment.

Do not generate `GUIDE.md`, an instructor solution, or an automated checker by default. Add these or student exercise instructions only when explicitly requested, and preserve the no-tests preference unless the user changes it.

## Validate without adding tests

Validation is work performed by the agent, not a test suite to leave in the starter.

1. Verify wrapper/runtime versions and dependency resolution.
2. Build/package with tests skipped, using a command appropriate to the project, such as `./mvnw -B -ntp package -DskipTests`.
3. Confirm the executable artifact has the correct entry point when applicable.
4. Start the application when the necessary services are available. Use an available localhost port, inspect startup results, and make a simple read-only HTTP request if appropriate. Do not add a controller solely to obtain HTTP 200.
5. Stop only processes started for verification. Do not disrupt another application or leave a verification server running.
6. Verify that no topic implementation, test code, test folders, solution files, or generated build outputs were accidentally included.
7. Check formatting and changed paths, preserving unrelated work.
8. Verify retained prerequisite behavior, not only that the server starts. In the full teaching workflow, `api-verifier` executes a baseline-specific collection stored outside the baseline. This does not authorize test files or checker scripts in the student project.

When modules must remain empty, validate using a temporary copy so `target/` folders do not clutter the delivered scaffold. Be clear that a temporary-copy build is not an independent guide-only reproduction.

If the environment blocks startup, report the blocker and exact remaining setup instead of claiming the starter was runtime-verified.

## Delegation and completion

Do not require a multi-agent teaching-project pipeline for a small starter. Follow the host's delegation policy; use subagents only when the user, project instructions, or another applicable skill explicitly requests them.

In the final handoff, state:

- the created project path;
- the supplied prerequisite functionality/configuration and omitted topic implementation;
- the entry point or startup command;
- build and startup checks actually performed;
- external prerequisites and any checks that remain unverified.

Do not commit, publish, add site catalog entries, or synchronize external repositories unless requested.
