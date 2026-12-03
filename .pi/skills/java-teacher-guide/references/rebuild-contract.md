# Independent guide-only reconstruction contract

This contract is for the coordinator. Supply the rebuilder's operating instructions directly; do not expose this repository just so it can read this file.

## Allowed inputs

- The final guide revision, read-only, identified by a content digest.
- An optional clean copy of the exact student baseline identified by a content manifest or snapshot digest. A guide that starts from scratch uses an empty workspace instead.
- Task metadata: attempt identifier, input/output locations, allowed resource boundaries, and the high-level learning outcome. Implementation-specific requirements and commands must be in the guide, not hidden in the handoff.
- Toolchains, third-party dependencies, and disposable services needed by the guide. Report anything required but undocumented.

The baseline may include the technical README, wrapper, build files, startup code, and other files genuinely supplied to students. Do not expose a completed reference implementation as a baseline. If it already contains a completed solution, stop and ask for the correct starter.

## Prepare the baseline without leaking the solution

1. Capture the actual supplied starter, including intended uncommitted files. Record relative paths and file-content hashes, plus executable permissions where needed.
2. Prepare an explicit allowlist of starter files. Exclude `.git`, host agent configuration, parent instructions unrelated to the exercise, secrets, IDE caches, `target/`, generated archives/viewers, prior reconstruction output, and completed solutions.
3. If the teacher guide is alongside the starter, supply it separately as the guide, not as extra baseline documentation.
4. Reject symlinks escaping the allowed inputs; do not copy a link to the checkout or another solution.
5. Verify that the sanitized copy retains every intended starter file. Record exclusions, and ensure the guide's baseline description matches the copy. Do not silently remove a starter dependency.
6. Preserve this immutable snapshot across retries. If the user authorizes changing the student baseline, record a new identity and restart verification for that new baseline.

## Real isolation is a prerequisite

Use a fresh container or equivalent isolated runtime for the rebuilder agent **and all of its tools**. Expose only the approved inputs and writable reconstruction/report locations. A host agent running selected build commands inside Docker is not an isolated agent if its other tools can still read the checkout.

Do not expose:

- The parent checkout, reference solution, Git history, author notes, diffs, or earlier attempt reports.
- Broad host mounts, a Docker socket, privileged host access, or an unrestricted host tool/MCP bridge.
- Shared project build outputs or local Maven artifacts containing a solution from previous attempts.

Use a fresh project artifact repository/cache, or a vetted cache of third-party dependencies only. Do not load parent conversation history, unrelated project instructions, or implementation-bearing skills into the rebuilder. Provide only the minimum runtime authentication required; never copy credential stores or include secrets in reports.

Before launching, record the runner's filesystem and tool-access boundaries. A separate directory, worktree, fresh session, or a prompt saying "do not read the solution" does not establish isolation. If the runner cannot enforce these boundaries, report **blocked** without launching the rebuilder against the checkout.

Use the repository-root path `scripts/teaching_pipeline/README.md` for the runner's concrete prerequisites and invocation. Do not replace its enforced network policy with default Docker bridge networking: the agent must not reach teacher-host services or fetch a reference solution through unrestricted network access. Provision model credentials explicitly for the attempt rather than mounting host OpenCode state.

Network access may fetch the dependencies documented in the guide, but must not expose solution repositories or host services outside the approved verification scope. Ordinary language/tool documentation is allowed only to understand syntax and tool use, not to supply missing exercise implementation.

## Fresh-agent handoff

Launch a new `guide-only-rebuilder` session for each attempt, not a continuation of the author, reviewer, or previous rebuilder. Do not pass implementation explanations, proposed repairs, previous failure logs, or author build results.

State:

- Read the guide and optional baseline only; modify only the disposable reconstruction workspace.
- Follow instructions in order, recording commands and outcomes.
- Do not edit the guide or baseline input.
- Do not invent missing files, imports, dependencies, bean configuration, SQL, or behavioral rules. If an essential instruction is missing or wrong, report a guide defect instead of silently fixing it.
- Build, start, and execute documented behavior checks using only authorized disposable services.
- Do not add tests or checker scripts unless explicitly part of the requested guide.
- Stop only processes created for this attempt, record evidence, and report the result.

The rebuilder may perform ordinary execution details such as creating a named directory. It must not use expertise to fill a missing implementation step. An author extracting code blocks automatically is useful preflight, not a substitute for this attempt.

## Success and failure

For full `java-teaching-project` preparation, the coordinator must additionally have `api-verifier` execute the same completed collection revision against reference and replica. This collection can remain outside the rebuilder's inputs. A rebuilder's own PASS report is evidence to inspect, not a substitute for independently checking the running result.

Use these result categories:

- **PASS:** final guide followed without undocumented solution changes; project builds, starts, and passes all documented behavior checks.
- **GUIDE_DEFECT:** an omission, contradiction, wrong command, incomplete file, or incorrect expected result prevents completion.
- **ENVIRONMENT_BLOCKED:** isolation, tool installation, dependency access, permissions, or an external service is unavailable. State which checks were not reached. An undocumented required dependency is also a guide defect; report both when relevant.
- **PARTIAL:** some checks succeed but build, startup, or behavior verification is incomplete. Never call this independently verified.

A process starting is not proof of correct behavior. A successful build is not proof of startup. Manual `curl` commands should check meaningful response fields and status, not merely connectivity. Apply the guide's own meaningful checks for non-HTTP exercises.

Use only disposable, authorized data and service instances. Never repoint the attempt at the teacher's existing database to work around a missing isolated service. If runtime provisioning needs approval, request it and keep the result unverified until obtained.

## Correction loop

1. On a guide defect, the rebuilder returns the failing step, command, relevant output, and missing or conflicting instruction. It does not patch the guide.
2. The author corrects the guide. If the requested behavior is wrong or unclear, resolve scope rather than silently changing the exercise.
3. Restart with a new agent, a fresh copy of the same baseline, clean project build artifacts, and disposable service state reset to the documented starting conditions. The next agent receives only the revised guide, baseline, and allowed task metadata.
4. Allow at most **three total attempts** by default. Stop early on PASS. After three failures, report the remaining defects and ask before more attempts.
5. Stop on unresolved environment or permission blockers instead of repeatedly consuming attempts. Do not classify them as successful guide reconstruction.
6. A guide change after PASS invalidates that verification; a new final revision needs a fresh successful attempt.

The coordinator may retain failure reports to repair the guide, but must not pass them to subsequent rebuilders.

## Required report

Record:

- Attempt identifier, guide digest, baseline identity or "from scratch", and isolation method.
- Tool versions, workspace, and authorized disposable services used.
- Commands, exit codes, relevant output, and build/startup/behavior results separately.
- Each ambiguity, missing instruction, deviation, and assumption; no secrets.
- Final category, unresolved blockers, and checks not performed.
- Evidence paths and cleanup performed.

Keep reports outside the student baseline. Report an unavailable isolated runner honestly. Do not claim an independent reconstruction from an author-side temporary-copy build or a reviewer reading the guide.
