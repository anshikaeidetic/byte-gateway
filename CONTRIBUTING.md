# Contributing to Byte

The API is in `apps/api`, the admin portal is in `apps/web`, and the streaming sidecar is in `engines/byte-gateway`.

## Your first change

1. Fork the repository, clone your fork and create a branch for one change.
2. Run `python examples/repeated_read.py` with Python 3.12. This checks the encoder without installing the stack or using a provider key.
3. For runtime changes, follow the [local setup](README.md#run-the-gateway) and include a test that reproduces the problem.
4. Commit under your own identity and open a pull request against `main`. Describe the behavior before and after, the checks you ran and any limits on your results.

For a documentation change, check the edited links and run any commands you changed. For a performance claim, give the inputs, baseline, measurement units and reproduction steps. Label synthetic results clearly.

Do not commit credentials, local databases, benchmark output, coverage working files, or generated dependency directories.

## Required checks

| Command | Gate |
|---|---|
| `npm run check:migrations` | Linear Alembic graph, fresh migration, and ORM schema drift. |
| `npm run check:api` | Python source compilation. |
| `npm run lint:python` | Ruff over API and scripts. |
| `npm run check:web` | Portal typecheck and lint. |
| `npm run quality:gate` | Deterministic source-quality ratchet. |
| `npm run security:audit` | Secret and deployment-hardening scan. |
| `npm run exact:matrix` | Exact policy, validators, surfaces, and harness catalog. |
| `npm run test:api` | Parallel API suite with branch coverage. |
| `npm run coverage:gate` | Coverage regression ratchet. |
| `npm run brand:scan` | Byte branding and secret-surface scan. |
| `npm run build:web` | Production portal build. |

For code changes run `npm run check:full`, `npm run build:web`, and `npm run brand:scan` from the repository root. Run `go test ./...` from `engines/byte-gateway`.

## Runtime changes

Preserve endpoint, credential, model, generation parameters, tools, stream mode, modality, and requested capabilities. Do not add endpoint switching or caller-controlled optimization overrides.

An optimization must be registered in `exact_optimization.py` with explicit surfaces, capabilities, invariants, telemetry, and a quality validator. Activation is per exact gate cell and must fail closed on timeout, uncertainty, untrusted usage, identity mismatch, quality failure, or latency regression.

Only provider-reported, cache-skipped, or paired-measured savings can enter headline telemetry. Guards and observations are proof infrastructure, not savings methods.

## Migrations

Alembic revisions are linear and contiguous. The revision matches the four-digit filename prefix. Use real boolean server defaults. Run the complete migration chain into a fresh database and compare every current ORM table and column before delivery.

Historical migrations stay immutable. Current removals belong in the new head migration; current runtime models and routes must not retain compatibility tombstones.

## Tests

Scale coverage to the behavior changed. Adapter and gateway work includes nonstreaming, streaming, tools, malformed arguments, empty turns, failed tools, retries, native errors, cancellation, usage accounting, and parameter identity. Harness changes validate every generated configuration and replay both supported protocols.

Live provider checks are opt-in and read credentials only from process environment. Never write or print a live key.

## Baselines

`scripts/quality_baseline.json` and `scripts/coverage_baseline.json` are ratchets. Regenerate a baseline in the same commit only when an intentional architecture change makes the old tracked set obsolete.
