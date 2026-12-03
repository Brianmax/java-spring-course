# Executable API collection contract

## Default format and placement

Use Postman Collection v2.1 JSON, normally `collections/completed.postman_collection.json` and `collections/baseline.postman_collection.json`, outside student source. A user-selected Bruno JSON export is acceptable only with its actual supported import/run commands demonstrated; do not assume any arbitrary JSON is directly runnable.

The collection is an executable check artifact. Saved requests without assertions are insufficient. Keep authentication tokens, passwords, generated IDs, and service URLs in variables, not committed response examples or live environment exports.

## Coverage

Map every agreed behavior to a named request/check. Include:

- Important success paths with expected statuses and meaningful body-field assertions.
- Invalid input, absent resources, and other in-scope error cases.
- For JWT, successful login/token capture, a protected operation with a valid token, and denied access without a valid token.
- Roles/permissions and 403 checks only when authorization is in scope. Refresh/expiry behavior only if agreed and reproducibly checkable; do not wait for hours or invent test-only production endpoints.
- A baseline-specific matrix for prerequisite behavior without the missing topic. For JWT, verify the business API without requiring token endpoints or login.

Use deterministic request ordering, unique per-run IDs or a fresh disposable data store, and an explicit repeatability/reset strategy. Keep secrets and valuable data out of checks. Do not weaken checks to match a broken implementation.

## Execution

Pin the Newman version in the topic's verification instructions. Install it in a dedicated tooling directory or use an explicitly pinned invocation, not an unbounded latest dependency. Record Node/Newman versions and the collection digest.

Example command shape, once the documented Newman version is installed:

```sh
newman run collections/completed.postman_collection.json \
  --env-var baseUrl=http://127.0.0.1:8080 \
  --reporters cli,json \
  --reporter-json-export /path/to/private-evidence/reference-api.json
```

The collection must reference `{{baseUrl}}`; no fixed teacher-host address. Do not pass real secrets on command lines. If disposable credentials are needed, use protected environment input files and document their lifecycle.

Require:

- CLI exit status zero, no request errors, and no failed assertions.
- At least one request and meaningful assertion coverage for each agreed behavior.
- Expected request/assertion counts; disabled/skipped checks cannot silently turn a failure into success.
- Explicit request/script timeouts and safe cleanup of data owned by that run.

Do not use `--suppress-exit-code` or hide failures with shell pipelines. A schema-valid JSON file or HTTP 200 alone is not a passing API verification.

## Reuse across reference and replica

Freeze the completed collection after reference verification. Run the exact same content digest against the independently rebuilt project, changing only approved environment inputs such as base URL and disposable data credentials.

The verifier may access this collection without giving it to the rebuilder. Do not hand the rebuilder reference source, author notes, or hidden implementation-specific instructions embedded in the collection. If the guide requires a collection as an input or created file, make that explicit and include all needed contents.

Any collection change requires both reference and replica verification again. Test data must start in equivalent fresh conditions; do not reuse IDs, tokens, or rows from the reference run against the replica.

## Evidence and repair

`api-verifier` reports target identity, collection identity, sanitized command, process exit code, request/assertion totals, failures, and raw report location. Keep raw Newman reports private: request headers/bodies and responses can contain tokens or credentials. Share only sanitized summaries and never commit credential-bearing runtime artifacts.

The verifier does not repair application source or silently alter assertions. The implementer fixes implementation defects; a scope/collection defect goes back to the coordinator for review before revising expectations. Missing service/tooling access is a blocker, not an application pass.
