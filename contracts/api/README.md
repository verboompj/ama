# Application-owned pilot contracts v1

- `pilot.v1.openapi.yaml`: combined versioned case, rules, evidence, scoring-adapter
  and offline-guidance interfaces. Path-level servers distinguish local services.
- `material-event.v1.schema.json`: durable local journal entry; **not** proof of
  Service Bus delivery, immutable storage or independent acceptance.
- `src/agent/definitions.py`: `pilot-agent.v1` prompts, five roles and typed
  function-tool schemas. `src/agent/tools.py` validates dispatch and preserves
  caller identity outside model arguments.

The BFF additionally proxies `/api/{cases|rules|evidence|predictions}[/{path}]`
for GET/POST/PUT only, preserving these v1 bodies, persona selector, idempotency and
correlation. It has no arbitrary target or model-selected URL.
`/healthz`, `/docs`, `/openapi.json` are direct-service diagnostics.
Synthetic persona headers are intentionally not authentication.

ML-owned request/response definitions remain read-only at
`../scoring/crop-score.v1.schema.json#/$defs/{request|response}`.
The adapter consumes `ml.scoring.score.Scorer.score`, not an invented model API.
Malformed ML requests/results become adapter `UNKNOWN` receipts with explicit
reasons; these are not relabelled valid ML response objects. The concrete
scorer's valid abstentions preserve all provenance and reasons.

Author consumer tests compare implemented route/method coverage, request fields,
real receipts, errors, journal entries and the published ML consumer. No
independent acceptance, live processing-region proof or production release implied.
