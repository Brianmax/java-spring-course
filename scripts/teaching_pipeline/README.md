# Isolated guide reconstruction runner

This runner stages an explicit student baseline and separate guide, then runs one fresh OpenCode or Codex CLI session in an unprivileged Docker container. OpenCode remains the default. The coordinator owns guide edits and the limit of three clean attempts. A model report is not independent verification; the coordinator must run the same API/Postman collection against the final replica.

## Fail-closed limits

Requires Docker with bridge networking and permission to create uniquely named runner resources. The rebuilder is attached only to a Docker `--internal` bridge with `com.docker.network.bridge.gateway_mode_ipv4=isolated` and `gateway_mode_ipv6=isolated`; IPv6 must remain disabled. The runner verifies daemon network settings and refuses a downgrade. Smoke verifies container settings, direct public and host/private route denial, successful allowlisted HTTPS through the proxy, and denial of forbidden/private proxy targets. The separate proxy container has egress and internal interfaces. Its CONNECT policy permits only explicitly supplied exact DNS names, resolves each destination once, rejects private, loopback, link-local, reserved, and multicast resolutions, and connects to that vetted IP (preventing a second DNS lookup/rebinding). Tunnel setup has a bounded connection timeout; established CONNECT/SSE tunnels remain blocking and the attempt timeout is the outer bound. There is no wildcard allowlist. This limits dependency/provider access; it does not make remote endpoints trustworthy. Never allowlist a host service, solution repository, or broad domain.

Neither backend receives host configuration, history, MCP settings, or sessions. OpenCode uses a dedicated provider key environment variable with `--provider-key-env`. Codex uses a credential-only JSON file with `--codex-auth-file`; the runner requires a regular non-symlink input with mode excluding group/other access, and filters it to `OPENAI_API_KEY`, `auth_mode`, `last_refresh`, and the four token fields (`access_token`, `refresh_token`, `id_token`, `account_id`). Extra config is rejected. Filtered auth JSON is sent through Docker stdin into a fresh `/home/runner/.codex/auth.json` on a guest-owned writable tmpfs (mode 0600); the host credential file is never mounted or copied to attempt output. Codex API-key auth is also placed in that file and is not passed as an environment variable to repository build commands. Do not pass a whole home/config directory. The credential input must be private and is never an approved guide/baseline input. No host project directory is mounted. Docker daemon administrators remain outside this boundary. No Docker socket, host port, host network, privileged mode, or additional capabilities are passed to the rebuilder.

Codex uses `--codex-sandbox workspace-write` by default. An explicitly selected `--codex-sandbox container` runs Codex with `--sandbox danger-full-access` only inside the same model-free verified, unprivileged, read-only-root, isolated-network Docker boundary. This treats the container and its Docker daemon as the security boundary; the selected credential is visible inside that runtime. There is no automatic fallback between modes. Container mode does not weaken external Docker/network restrictions. Use it only when its additional trust boundary is accepted. `workspace-write` smoke includes an unprivileged bubblewrap namespace check; failure blocks that mode and is not a reason to grant privileges.

## Build and checks

From the repository root, choose a unique image tag for this attempt:

```sh
IMAGE=teaching-guide-runner:attempt-001
python3 scripts/teaching_pipeline/runner.py build-image --image "$IMAGE"
python3 -m unittest discover -s scripts/teaching_pipeline/tests -v
python3 scripts/teaching_pipeline/runner.py smoke --image "$IMAGE"
python3 scripts/teaching_pipeline/runner.py smoke --image "$IMAGE" --engine codex
python3 scripts/teaching_pipeline/runner.py smoke --image "$IMAGE" --engine codex --codex-sandbox container
```

The image recipe installs Java 21, Node.js, curl, Python, bubblewrap, Maven, OpenCode CLI 2.4.2, and Codex CLI 0.172.0. The Codex `workspace-write` smoke checks that bubblewrap can create unprivileged Linux namespaces; failure blocks that mode. `container` smoke skips only that nested sandbox test and still runs all external isolation, network, auth-file, input-mount, workspace permission, and container-configuration checks. Do not work around a failed external check by granting privileges. Build needs Docker image-registry access. Java project builds should use the supplied Maven wrapper when present.

## One-attempt command

Create a manifest JSON containing `baseline_files` (array of explicit relative file paths) and `allowed_egress_domains` (array of exact DNS names, no wildcards). Use the actual final guide and starter paths. Do not include the reference implementation, secrets, or API/Postman collection unless it is genuinely a student input explicitly required by the guide.

```sh
python3 scripts/teaching_pipeline/runner.py attempt \
  --image "$IMAGE" \
  --manifest /path/to/attempt-input.json \
  --baseline /path/to/student-baseline \
  --guide /path/to/final-guide.md \
  --output /path/to/new-output-directory \
  --attempt-id attempt-001 \
  --agent-instructions /path/to/read-only-agent-instructions.md \
  --engine codex \
  --codex-sandbox container \
  --codex-auth-file /private/path/codex-auth.json \
  --timeout-seconds 3600
```

For OpenCode, omit `--engine` (or use `--engine opencode`) and supply its explicit `--model provider/model#variant` and `--provider-key-env VARIABLE_NAME`. Codex has no model override by default; add `--model` only when the coordinator has explicitly selected one. For Codex API-key auth, use `--provider-key-env VARIABLE_NAME` instead of `--codex-auth-file`. Do not supply both auth sources. Codex is run with `exec --ephemeral --ignore-user-config --skip-git-repo-check`; no resume/history is used. Omit `--codex-sandbox` for the safer default `workspace-write`; `container` must be selected explicitly. If an isolation smoke check fails, stop and report the blocker—do not add privileges or disable external isolation.

The output must not already exist and is made private. It holds staged inputs, an exported workspace, engine log, `result.json`, and sanitized `feedback.json`. Staging records content hashes and executable modes and rejects symlinks, unsafe/protected paths, likely secrets, and disallowed file types. A guest-owned Docker volume is initially populated by a nonroot container from the staged, read-only baseline mount; the baseline file bytes, modes, and UID are checked before the agent starts. No host checkout or host workspace is mounted into the agent. The workspace and Maven cache use invocation-owned Docker volumes and are exported only after the agent exits. The guide, baseline input, and agent instructions are read-only. Attempt-owned containers, networks, and volumes are cleaned up; the built image is retained and is only removed with the explicit `clean-image` command.

Optionally use `--with-postgres` to add an attempt-only PostgreSQL 16 Alpine container on the internal network. It runs as image UID/GID 70 with writable data/socket tmpfs and waits up to 60 seconds for readiness. Connection settings are supplied as `ATTEMPT_DB_URL`, `ATTEMPT_DB_USER`, and `ATTEMPT_DB_PASSWORD`; the guide must document the service and settings. No database is started otherwise.

Both backends receive `/inputs/report-schema.json` and are explicitly prompted to write `/workspace/report.json` using it. Every nested schema object rejects extra properties. The report includes `status` (`PASS`, `GUIDE_DEFECT`, `ENVIRONMENT_BLOCKED`, or `PARTIAL`), exact `guide_sha256` and `baseline_sha256`, `build`, `startup`, and `behavior`, plus `findings` objects with `step`, `file`, `expected`, `actual`, and `evidence`. Each check has a status and `{command, exit_code, output}` entries. PASS requires all three statuses PASS and nonempty successful command output. Codex uses `--output-schema` and `--output-last-message`; OpenCode is given the same schema and report path in its prompt. A missing/malformed report is an environment-format failure, never a guide defect. A successful agent report does not establish behavioral correctness. `feedback.json` gives an actionable next step for guide defects, infrastructure failures/timeouts, PASS, and partial results. Reports are not automatically fed into the next attempt. No correction loop is launched.

Command entries are ordered history, not a claim that setup never needed recovery. A PASS stage requires its terminal verification command to have exit code zero and meaningful output. Earlier failed setup commands remain in the report and require explicit recovery findings; they must never be removed or changed to zero. A failed terminal check is still rejected. The coordinator must corroborate final checks with execution events and independent API verification. When reconciling an older adapter's classification, retain its original exit status, report, and logs unchanged and write a separate hash-bound evaluation; do not rewrite historical evidence.

## Independent API verification

After a replica attempt, the coordinator—not the rebuilder—can run the exact completed Postman Collection v2.1 JSON against the replica. Install/pin Newman 6.2.1 in the coordinator's approved verifier environment, then use:

```sh
python3 scripts/teaching_pipeline/verify_api.py \
  --newman "$(command -v newman)" \
  --collection /path/to/completed-collection.json \
  --output /path/to/new-api-verification-evidence \
  --timeout-seconds 900 \
  --env-var baseUrl=http://127.0.0.1:8080
```

Output must be a new directory. `result.json` binds the collection SHA-256 to the pinned Newman version, process exit, assertion counts, and outcome; `newman.json` and `newman.log` preserve detail. It fails on wrong Newman version, invalid collection, timeout, nonzero Newman exit, zero assertions, or any assertion/failure. Keep the same completed collection hash for reference and final replica verification. This helper does not provision/start the API or assert readiness by itself; reference, baseline, reconstruction, and API evidence must all meet the coordinator's readiness gate.

## Tests / remaining validation

Offline unit tests cover path/staging exclusions, egress policy, Codex command/auth/report handling, feedback, and API evidence. Run both engine smoke commands to check installed CLI versions and network boundaries without model/provider calls. The Codex smoke additionally verifies namespace creation; it can fail on Docker hosts that prohibit unprivileged user namespaces. A successful smoke is not a successful reconstruction. This runner intentionally does not expose Newman or invent project-specific API checks.
