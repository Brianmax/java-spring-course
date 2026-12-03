# Teaching readiness gate

The coordinator owns this decision. A successful reference build or a rebuilder's self-reported PASS is not sufficient.

## Stage order and required evidence

| Stage | Prerequisite | Required result |
|---|---|---|
| Scope and plan | User-defined scope | Outcomes, exclusions, baseline boundary, verification matrix. |
| Reference | Plan reviewed; explicit approval gates satisfied | Build, startup, completed collection/behavior PASS. |
| Baseline | Reference verified | Build, startup, prerequisite behavior PASS; topic implementation absent. |
| Guide | Baseline verified and frozen | Complete file-by-file transformation to completed behavior. |
| Reconstruction | Final guide and baseline; isolated runner available | Fresh agent follows guide without hidden implementation assistance. |
| Replica verification | Reconstruction completed | Build, startup, same completed collection/behavior PASS. |
| Final review | All evidence available | No unresolved blocking findings. |

For an HTTP topic, the completed collection must pass against both the reference and replica with the same collection hash. Baseline verification must use the prerequisite-only checks, not pretend the absent topic exists. For non-HTTP work, record the equivalent executable behavior checks and why a collection is inapplicable.

## Record identities, not only PASS labels

Keep a coordinator-owned readiness record outside the student scaffold, such as a private `readiness.json`, identifying:

- Scope/plan revision.
- Solution source manifest, collection hashes, build/run commands, exit codes, and report locations.
- Baseline source manifest, executable permissions, prerequisite checks, and lesson-code boundary review.
- Final guide SHA256, baseline identity used by the rebuilder, attempt identifier, and enforced isolation method.
- Replica source manifest and build/startup/behavior evidence, including independent verifier output.
- Final review findings and resolutions.
- Overall state: `READY`, `BLOCKED`, or `IN_PROGRESS`, with outstanding items.

An agent's uncorroborated Boolean is not execution evidence. Check that report files exist, commands actually ran, meaningful assertions executed, and identities match the final files. Raw reports may contain secrets; retain them privately and summarize safely.

## Invalidation and correction

- Solution changes require relevant reference reverification and reassessment of the guide/baseline.
- Baseline changes require baseline reverification and a new complete reconstruction from that baseline.
- Guide changes require a new fresh-agent attempt from the start.
- Completed collection changes require reference and replica API reverification using that same revised collection.
- Relevant environment/startup changes require rerunning affected checks.

Default repair budgets are three reference verification rounds and three complete reconstruction attempts. Reaching a limit does not waive a gate: report remaining failures and ask before continuing. Unavailable infrastructure or missing permission means BLOCKED, not READY.

Ready means all gates passed for the final artifact revisions. Never say "ready to teach" while independent reconstruction, baseline startup, or final API verification remains unverified.
