# Byte

**Cut your AI API bill without changing your models, prompts or providers.**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-blue.svg)
![Go](https://img.shields.io/badge/go-gateway-00ADD8.svg)
![Next.js](https://img.shields.io/badge/next.js-admin%20portal-black.svg)

Byte is a self-hosted gateway and control plane for AI spend. Point your apps at Byte instead of the provider, and it forwards each call to the same provider, endpoint and model you already use. Along the way it removes work that doesn't need to be paid for twice (repeated context, duplicate calls, re-sent tool schemas) and shows you who is spending what.

If Byte can't prove a change is safe, the request goes through untouched.

## Why Byte

- **Same provider, same model.** A request never moves to a different provider, endpoint or model. Byte changes how the call is packaged, and any change that could affect the answer must pass paired checks first.
- **Proven savings, not estimates.** Savings count only when they show up in provider usage, skipped provider work, paired checks or your billing records.
- **One view of AI spend.** See cost by person, team, tool, model and cost centre, matched against invoices and provider billing.
- **Private by default.** Prompts, responses and tool results are not stored unless an administrator turns that on.
- **Self-hosted.** Runs in your own infrastructure with your own provider keys.

## Who it's for

Teams that run AI in production across several apps, agents or coding tools and want to lower the bill and know where it goes, without retraining people or rewriting prompts.

## How it works

```text
 your apps, agents and coding tools
                 │  (a Byte key per app, person or team)
                 ▼
 ┌───────────────────────────────────────┐
 │  Byte gateway                         │
 │  plan savings in ≤ 25 ms, or pass     │
 │  the request through unchanged        │
 └───────────────────────────────────────┘
                 │  same provider, endpoint and model
                 ▼
 the provider APIs you already use (Gemini, Bedrock, Azure, Vertex, Cohere …)
```

Each Byte key is bound to a harness, a model, a person or service, a team and an optional cost centre. `model: auto` resolves to the model bound to the key, and a request for a different model is rejected before any provider call.

The gateway supports chat completions, text completions, Responses, Messages, embeddings, Gemini generateContent and Interactions, Cohere, Vertex, Bedrock, Azure, batch, streaming, tools and multimodal requests. It ships setup files for 53 coding tools and agent harnesses.

## How the savings work

Byte combines six methods, each working on a different part of a request:

| Method | What it saves |
|---|---|
| `byte_cache_lattice` | Places provider prompt-cache breakpoints and TTLs where they lower net cost. |
| `byte_causal_context` | Sends only what changed in long conversations and agent runs, while keeping constraints, failures, citations and current state. |
| `byte_tool_graph` | Stops re-sending the same tool schemas, using the provider's own deferred loading where it is certified. |
| `byte_asset_ledger` | Reuses embeddings and repeated files instead of paying for them again. |
| `byte_exact_work` | Merges identical calls made at the same moment and safe retries, without replaying normal model answers. |
| `byte_verbatim_rail` | Research method for vision models that protects identifiers, numbers, hashes and citations exactly. Off by default. |

Planning a request takes at most 25 ms, or 10% of the direct call's typical latency if that is lower. If planning runs out of time or isn't sure, the original request goes out as it was.

Algebraically exact methods turn on straight away. Methods that depend on a provider feature need a successful capability probe first. Methods that rely on the model's interpretation must pass two independent windows of at least 30 paired requests, with no request that worked directly failing through Byte, and no added latency. Any quality regression, accounting mismatch, latency failure or malformed output switches the method off again.

### What to expect

Savings are measured over all traffic, including requests Byte leaves alone:

```text
reduction = sum(direct_cost - byte_cost) / sum(direct_cost)
```

Byte's design target is a reduction of at least 25% at a 95% lower confidence bound. That is a target, not a published benchmark: your result depends on how much repeated context, tooling and duplicate work your traffic has.

## Spend analytics

The admin portal covers AI Spend, People, Tools, Requests, Optimization Lab, Connections, Budgets and Reconciliation. It combines Byte's own request records with read-only provider, cloud billing, seat, FOCUS, CSV and invoice sources. Reconciliation trusts invoice totals first, provider cost APIs second and price calculations third, and keeps the source amount and currency.

Access uses organization-scoped roles with SCIM and SSO: owners and admins see the workspace, managers see their teams, billing users see redacted financial views, members see their own usage and viewers see aggregates only.

## Quickstart

You need Node.js 20+, Python 3.12+ and Go.

```bash
git clone https://github.com/anshikaeidetic/Bytevion2.0.git byte
cd byte
cp .env.example .env
npm --prefix apps/web install
python -m venv .venv
```

Activate the virtual environment, install the API and build the Go gateway.

**Windows (PowerShell)**

```powershell
.\.venv\Scripts\Activate.ps1
pip install -r apps/api/requirements.txt
npm run build:gateway
```

**macOS and Linux**

```bash
source .venv/bin/activate
pip install -r apps/api/requirements.txt
(cd engines/byte-gateway && go build -o byte-gateway .)
export BYTE_GATEWAY_BIN=engines/byte-gateway/byte-gateway
```

Then start the API and the portal in two terminals:

```bash
npm run dev:api
npm run dev:web
```

| Service | URL |
|---|---|
| API and gateway | `http://127.0.0.1:8010` |
| Admin portal | `http://127.0.0.1:3000` |
| Streaming sidecar | `http://127.0.0.1:8090` |

Local development uses SQLite by default. Open the Integrations page in the portal to get setup files for your tools.

## Configuration

`.env.example` lists every setting. A shared deployment needs at least:

```dotenv
BYTE_ENV=production
BYTE_SECRET=replace-with-a-long-random-secret
BYTE_DATABASE_URL=postgresql+asyncpg://user:pass@host:5432/byte
BYTE_API_URL=https://admin.example.com
BYTE_WEB_ORIGIN=https://admin.example.com
NEXT_PUBLIC_BYTE_API_URL=https://admin.example.com
```

Shared deployments use PostgreSQL and run `alembic upgrade head`. Provider credentials are read from environment variables and are never stored or printed. Connector secrets are encrypted, write-only and redacted from logs. Container and AWS definitions are in `deploy/aws`.

## Repository layout

| Path | What's there |
|---|---|
| `apps/api` | FastAPI control plane, gateway, savings policy, proof worker and analytics |
| `apps/web` | Next.js admin portal |
| `engines/byte-gateway` | Go streaming sidecar for native provider traffic |
| `deploy/aws` | Dockerfiles, CloudFormation and build spec |
| `scripts` | Build, security, migration and endpoint matrix checks |

## Tests and checks

```bash
npm run check
npm run test:api
npm run coverage:gate
npm run build:web
(cd engines/byte-gateway && go test -race ./...)
```

`npm run exact:matrix` checks the six savings methods, the native surfaces, the accounting and all 53 harness configurations without live credentials.

## Status and limits

- Byte is under active development, and APIs and settings may change between versions.
- The local deploy and stop helpers (`npm run deploy:dev`, `npm run stop:dev`) are PowerShell scripts. On macOS and Linux, use the manual steps above.
- `byte_verbatim_rail` is a research feature and is off by default.
- The 25% figure above is a design target, not a measured result.

## Contributing and security

Contributions are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md). Please report vulnerabilities privately as described in [SECURITY.md](SECURITY.md), or email security@bytevion.com.

## License

MIT © 2026 [Bytevion](https://bytevion.com). See [LICENSE](LICENSE).
