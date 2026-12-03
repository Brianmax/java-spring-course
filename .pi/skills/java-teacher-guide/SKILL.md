---
name: java-teacher-guide
description: Creates or revises a teacher-only, step-by-step Java or Spring solution guide from a student baseline. Includes every created or modified file in full and requires a fresh isolated guide-only rebuilder, correction of guide defects, and up to three clean reconstruction attempts. Does not implement the solution in the student starter or generate tests.
---

# Java Teacher Guide

Write the instructor's solution guide, then prove that a new agent can complete the project using only that guide and the student baseline. Writing the guide and independently verifying it are separate outcomes.

## Routing and boundaries

- Use this skill for teacher guides, instructor walkthroughs, and requests to complete an exercise step by step from an existing starter.
- Use `java-student-project` for the runnable student starter, without exercise instructions or a solution.
- Use `java-teaching-project` when a complete reference implementation is also explicitly requested. That workflow uses the same independent reconstruction contract.
- Do not implement the solution in the student starter. Write `TEACHER_GUIDE.md` alongside it by default, or use the requested location. Do not add it to student downloads or site catalogs without permission.
- Do not generate tests, `src/test` folders, API-check scripts, or an instructor solution repository by default. Manual build, startup, and API commands in the guide are allowed.
- When called as a stage of `java-teaching-project`, start only after the reference and baseline have passed their checks. Derive the guide from that exact baseline to the verified solution; preserve already-supplied prerequisite functionality. The pipeline's JSON collections and separate API verifier remain required outside student source.
- Do not commit or publish unless requested.

## 1. Establish the baseline and outcome

Read `AGENTS.md`, the starter's build files, initializer, properties, and technical README. Reuse already agreed topic, features, versions, and environment details. Ask focused questions only when a material choice remains unresolved.

Identify:

- The exact student baseline directory and its current contents, including uncommitted starter files when relevant.
- The expected completed behavior and exclusions.
- Which files the teacher must create, modify, and leave unchanged.
- Required tools and external services, and permission to provision disposable verification resources.

Record a content manifest or snapshot digest of the baseline before authoring. If the guide lives in the baseline directory, exclude the guide itself from the starter snapshot. Do not treat Git HEAD as the baseline when the student starter includes uncommitted work.

Summarize scope and preserve approval gates. A request for the guide authorizes writing the guide, not modifying the student source or existing databases.

## 2. Author a complete guide

Write in the course's language, normally Spanish. Include:

1. Purpose, baseline identity, prerequisites, and the exact working directory.
2. An inventory of every created, modified, and unchanged file.
3. Ordered steps, with the exact relative path and **complete final contents** of every file to create or modify. Include packages, imports, annotations, build settings, configuration, and any necessary SQL or scripts. Do not use ellipses, hidden setup, or instructions to copy from another solution.
4. Explanations of each milestone and the dependency direction it teaches.
5. Copyable build checkpoints that compile at that point in the sequence.
6. Service setup, safe connection overrides, packaging, startup, and observable expected behavior.
7. Manual checks of the exercise's important behavior, including representative error cases when applicable.
8. Troubleshooting, educational limitations, and safe cleanup.

Unchanged baseline files need not be repeated in full. Any required changes to them must be listed and shown. Distinguish commands that compile/package from checks that exercise behavior; `-DskipTests` is not evidence that tests passed.

Do not silently upgrade dependencies or expand the exercise. Keep existing preferences such as PostgreSQL-only runtime, no profiles, and no generated tests unless the user changes them. Use a dedicated verification database rather than valuable or shared data; document schema-changing settings explicitly.

An author-side extraction/build can catch mistakes before independent verification. It does not replace a fresh rebuilder following the guide.

## 3. Require independent reconstruction

Read `references/rebuild-contract.md` and follow it in full. It is the shared contract for baseline preparation, real isolation, fresh-agent handoffs, success criteria, retries, and evidence.

After the guide is ready, the coordinator must launch a **new `guide-only-rebuilder` agent**, using an isolated runner whose tools cannot access the reference implementation or parent checkout. Use the tooling documented at the repository-root path `scripts/teaching_pipeline/README.md` subject to its prerequisites. A normal child session in this checkout is not that runner.

The rebuilder may receive only the guide, the clean student baseline when applicable, non-solution task metadata, and the required tools/services. It must follow the guide, not infer missing implementation. It reports gaps; the author fixes the guide.

For each retry:

1. Correct the guide using the failure report.
2. Freeze the new guide revision and preserve the same baseline.
3. Start a fresh agent session in a fresh isolated workspace and reset disposable verification services.
4. Rebuild from the beginning, without previous project artifacts or failure explanations.

Default to **three total reconstruction attempts**, stopping early on success. After three failed attempts, report the remaining blocker and ask before continuing. Environment or permission blockers must be reported separately from guide defects; do not keep rewriting a correct guide to hide unavailable infrastructure.

If a suitable isolated runner or required service is unavailable, stop at **blocked/unverified**. Do not weaken isolation, substitute author self-review, or call a temporary-copy build independent verification.

## 4. Completion and evidence

The guide is independently verified only when a fresh attempt follows the final guide revision without undocumented implementation changes, builds successfully, starts successfully, and completes the documented behavior checks. A build-only result is partial, not complete verification.

In the full teaching pipeline, `api-verifier` must also execute the same completed collection revision against the replica as against the reference. The coordinator may provide that collection to the verifier without revealing it to the rebuilder. A rebuilder's self-reported PASS alone does not establish topic readiness.

Report:

- Guide path and baseline identity.
- Files changed in the authored repository; confirm student source remains unchanged.
- Attempt count, guide revision, and isolation method.
- Build, startup, and behavior results separately, with log/report locations.
- Guide defects corrected and the final attempt's result.
- Any blocked or unverified checks.

Keep verification reports outside the student scaffold unless requested. Clean up only disposable resources created for verification after recording evidence. Do not delete user data or existing services.

## Host behavior

This skill directs the coordinator; it is not an automatic file watcher or an isolation implementation. Agent configuration supplies the rebuilder's role, but the host still needs a real isolated runner. Never claim such a runner exists merely because the agent is configured.

Use only agent roles exposed by the host. If unavailable, report independent reconstruction as blocked. In Pi, preserve `agentScope: "project"` (or `"both"` when needed) and `confirmProjectAgents: true` when using the project subagent extension.
