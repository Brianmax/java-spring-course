---
name: java-teaching-project
description: Coordinates a teaching topic from scope interview through a verified reference implementation, executable Postman JSON collection, runnable student baseline without the lesson topic, teacher guide, and isolated guide-only reconstruction. Uses planner, implementer, API verifier, reviewer, and rebuilder roles; the topic is ready only after the reference, baseline, and replica work. For starter-only requests use java-student-project; for guide-only requests use java-teacher-guide.
---

# Java Teaching Project

Own the complete preparation of a topic for class. A finished reference application alone is not a finished teaching topic.

## Routing

- Use this workflow when preparing a new topic end to end: completed instructor application, student baseline, API checks, and teacher guide.
- For only a student starter, use `java-student-project`; do not silently expand that request into this full pipeline.
- For only a teacher walkthrough from an existing baseline, use `java-teacher-guide`.
- Preserve explicit approval gates, unrelated work, and existing project conventions. Do not commit, publish, or change site catalogs without permission.

## Roles and artifacts

The main coordinator owns ordering, handoffs, repair loops, and the final readiness decision.

| Role | Responsibility |
|---|---|
| `teaching-project-planner` | Plan the agreed scope, completed behavior, baseline boundary, and verification criteria. |
| `teaching-project-implementer` | Implement the reference, produce collections, then create the baseline and guide in separate assigned stages. |
| `api-verifier` | Execute the collections against reference, baseline, and replica; report failures without changing expectations to hide defects. |
| `guide-only-rebuilder` | In an isolated runtime, reconstruct a fresh baseline copy using only the guide. |
| `teaching-project-reviewer` | Read-only review of scope, artifacts, evidence, and readiness. |

Use a single writer per artifact at a time. The same implementer may perform successive stages, but do not ask it to write the guide before the baseline is verified. API verification is separate from read-only review.

Keep completed solution, student baseline, teacher documentation, collections, and verification evidence separate. For a new topic, an example layout is:

```text
projects/<topic>/
  solution/
  baseline/
  teacher/TEACHER_GUIDE.md
  collections/completed.postman_collection.json
  collections/baseline.postman_collection.json
```

Keep disposable replicas, transcripts, credentials, and raw runtime reports outside student downloads and tracked source. Respect an already agreed layout rather than moving existing projects.

## Stage 1. Agree the scope

Load `grill-me` and ask focused questions about the new topic before implementation. Reuse known details. For JWT, explicitly distinguish authentication from roles/permissions, and decide whether refresh tokens or other features are in scope. Do not add optional features automatically.

Agree:

- Learning outcome, prerequisites, included features, and exclusions.
- Stack/versions, external services, and safe disposable verification resources.
- Completed API contracts and observable acceptance criteria.
- What the baseline already implements versus what the class will add.

Once the scope is agreed and the user requested the full workflow, proceed through planning and implementation without requiring another approval round by default. Pause if the user requested plan approval or a material scope decision remains unresolved.

## Stage 2. Plan both sides

Delegate to `teaching-project-planner`. Require:

- Reference application design and milestone sequence.
- A **baseline boundary** identifying retained prerequisite behavior and omitted topic implementation.
- Completion/baseline API check matrices, collection format, data setup/reset strategy, and expected responses.
- Required guide file changes, environment permissions, isolation requirements, artifact paths, and risks.

Review the plan against the scope before assigning implementation. Do not run reference and baseline construction in parallel: baseline creation follows successful reference verification.

## Stage 3. Implement and verify the reference

Assign the complete reference application to `teaching-project-implementer`. Build/package and start it against dedicated disposable data. Do not add JUnit tests or other application test suites unless requested.

After implementation, produce a **Postman Collection v2.1 JSON** by default. Read `references/api-verification.md`. It must include executable assertions, not merely saved requests. Bruno JSON may replace it when explicitly selected, with a documented, working CLI execution path.

Delegate execution to `api-verifier`:

1. Run the completed collection against the running reference.
2. Require successful requests and assertions, with process exit status and evidence.
3. Return failures to the implementer, fix the implementation, rebuild/restart, and rerun the full relevant collection.
4. Do not proceed to baseline construction until reference build, startup, and behavior checks pass.

Missing tools/services/permissions are blockers, not passing checks. Bound automatic repair to three verification rounds by default; after that, report remaining defects and ask before further attempts. Never weaken assertions or remove agreed behavior just to pass.

## Stage 4. Create and verify the student baseline

After the reference passes, assign a separate baseline stage using `java-student-project`.

**Baseline = working prerequisite application minus the topic taught in class.** It is not necessarily empty. For JWT, preserve the business API, database mapping, services, and startup configuration, while omitting token issuance/validation and the agreed security features. Do not leave a broken security dependency, filter, annotation, or seed assumption behind.

- Create a separate baseline; never strip features from the only reference copy.
- Keep dependencies/configuration needed to start and to begin the lesson, but no completed topic code, commented-out answers, or student exercise instructions.
- Keep its README technical. Do not generate test classes, `src/test`, or API-check scripts in the baseline.
- Verify baseline build, startup, and the prerequisite API behavior using a separate baseline collection or explicit prerequisite-only subset. Do not expect missing lesson endpoints to pass the completed collection.
- Keep collections outside the baseline by default. Collection-based verification is authorized by this workflow; it does not authorize JUnit tests.

If the baseline fails, repair and reverify it before proceeding. Freeze its actual contents with hashes/permissions after PASS. Do not use Git HEAD when intended files are uncommitted.

## Stage 5. Write the guide from baseline to completion

Use `java-teacher-guide` to write the exact transformation from the verified baseline to the verified completed application.

Include every created/modified file with its path and full final contents, including necessary configuration, SQL, and build changes. Classify unchanged files. Cover ordered copyable steps, compiling checkpoints, setup, startup, verification, and educational limitations. Do not describe rebuilding already-supplied prerequisite functionality as if it were absent.

The completed collection is coordinator-owned verification material. If the guide tells the reader to create or modify a collection, include its full contents too. Otherwise the independent API verifier can run it externally after reconstruction; do not leak it to the rebuilder as hidden implementation help.

## Stage 6. Reconstruct independently and repair

Read `../java-teacher-guide/references/rebuild-contract.md`. Use the isolated runner documented at the repository-root path `scripts/teaching_pipeline/README.md`, subject to its runtime prerequisites and network/credential restrictions.

Launch a **new agent inside the isolated runtime**, not a host subagent that can still access the solution. Supply only the frozen baseline, final guide, and non-solution operating metadata.

- The rebuilder implements by following the guide and reports missing/wrong instructions; it must not invent fixes or inspect reference code.
- After reconstruction, run `api-verifier` against the replica using the **same completed collection revision** as the reference, with fresh equivalent data and environment overrides.
- A rebuilder claiming PASS does not replace independently executing the API checks.
- On a guide defect, fix the guide and start a new agent with another clean copy of the same baseline. Do not provide prior failure reports or artifacts to the next rebuilder.
- If reference behavior itself was wrong, fix/reverify the reference and reassess baseline, collection, and guide. Do not patch only the replica.
- Default to three total reconstruction attempts. After three failures, or an unresolved infrastructure/permission blocker, report **blocked, not ready**.

Changes to the baseline, guide, solution, collection, or relevant startup configuration invalidate affected verification. The final evidence must match final artifact identities.

## Stage 7. Apply the readiness gate

Request `teaching-project-reviewer` review, then resolve material findings and rerun affected checks. Follow `references/readiness-gate.md`.

Say **ready to teach** only if all of these pass:

1. Reference: build, startup, completed behavior.
2. Baseline: build, startup, retained prerequisite behavior; lesson implementation absent.
3. Guide: complete transformation from that exact baseline.
4. Replica: final-guide-only reconstruction, build, startup, and the same completed behavior checks.
5. Review: no unresolved blocking findings.

For non-HTTP topics, document appropriate executable behavior checks instead of inventing an API or collection.

## Reporting and safety

Report artifact paths/identities, actual commands, separate build/startup/behavior results, verification reports, attempt count, fixed defects, and unverified checks. Do not label partial work or an unavailable isolated runner as ready.

Use current course versions; do not silently upgrade the stack. Keep security simplifications explicit, and never imply that an educational JWT configuration is production-ready. Never embed real secrets, mutate valuable/shared databases, or stop processes not created for verification.

If delegation is unavailable, authoring may proceed sequentially, but independent reconstruction and final teaching readiness remain blocked. Never claim a role ran when it did not.

In Pi, preserve `agentScope: "project"` (or `"both"` when needed) and `confirmProjectAgents: true` when using the project subagent extension.
