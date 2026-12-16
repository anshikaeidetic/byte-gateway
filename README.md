# Byte

**A self-hosted AI gateway for teams that pay for the same context twice.**

Byte sits between your apps and their model APIs. It can combine identical requests that arrive together, reuse cached input and send just the change when an agent reads a file again. You keep the provider, endpoint and model. The console shows what each request cost and which work Byte skipped.

[Try the demo](#try-the-demo) · [Run the gateway](#run-the-gateway) · [Contribute](CONTRIBUTING.md) · [MIT license](LICENSE)

## One line changed. Why send all 400 again?

An agent reads a file, edits one line and reads it again. Byte keeps the first read in full. For the second, it creates a patch and checks that applying it reproduces the updated file byte for byte.

| Second read in the included example | UTF-8 bytes |
| --- | ---: |
| Full file | 6,180 |
| Patch with reconstruction instructions | 717 |
| **Difference** | **5,463 fewer bytes** |

This measures one synthetic tool result. The rest of the conversation still travels with the request. Token counts, model behavior and actual charges depend on the workload. The demo checks reconstruction only.

## Try the demo

With Python 3.12, run these commands in a terminal. After cloning, the demo runs offline using only the standard library. It needs no account or API key.

```sh
git clone https://github.com/anshikaeidetic/byte-gateway.git
cd byte-gateway
python examples/repeated_read.py
```

```text
One line changed in a 400-line file.
Second read: 6180 bytes
Byte patch including instructions: 717 bytes
Reconstructed file: exact match
```

[Read the example](examples/repeated_read.py) or [inspect the encoder](apps/api/byte_api/context_state_graph.py). Try changing a second line and compare the patch size.

## What changes in a real request?

| When your app… | Byte can… |
| --- | --- |
| Sends identical calls at the same time | Share work across eligible requests while keeping their responses separate. |
| Repeats a long prompt prefix | Place cache boundaries where the provider supports them. |
| Reads a changing file in an agent loop | Encode the change against an earlier full copy. |
| Sends the same tool definitions each turn | Defer tool loading on endpoints that support it. |
| Reuses files or embeddings | Reuse eligible assets within their allowed scope. |

Byte scopes keys to a tool and model. A request for a different model is rejected before it reaches the provider. When a valid request has no eligible optimization, Byte forwards it unchanged.

Some changes require a capability check or a comparison against direct calls before activation. A successful local reconstruction alone cannot establish equivalent model output. See the [optimization rules](apps/api/byte_api/exact_optimization.py) and [API guide](apps/api/README.md).

## Run the gateway

For local development, use Python 3.12, Node.js 22 and Go 1.26.2. Start in the repository root. The development defaults use SQLite and disable authentication. Keep the services on your own machine.

### 1. Install dependencies and build the streaming sidecar

**macOS and Linux**

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r apps/api/requirements.txt
npm --prefix apps/web ci
(cd engines/byte-gateway && go build -o byte-gateway .)
export BYTE_GATEWAY_BIN=engines/byte-gateway/byte-gateway
```

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r apps/api/requirements.txt
npm --prefix apps/web ci
npm run build:gateway
```

### 2. Start the API and console

Run `npm run dev:api` in the same terminal. Check [the health endpoint](http://127.0.0.1:8010/healthz) for `{"status":"ok"}`.

In another terminal at the repository root, run `npm run dev:web`. Open [the console](http://127.0.0.1:3000) and go to Integrations. Choose your tool, set up a scoped Byte key and use the generated configuration. Live provider requests can incur charges.

### 3. Check the results

Start with one app. Compare its request history with direct calls on the same model and inputs. Use provider usage and billing records to verify any cost difference. In the console, break down spend by team, tool and model.

For a local check without paid traffic, run `npm run exact:matrix` in an activated environment. It checks the optimization registry, API routes and [53 tool configurations](apps/api/byte_api/harness_catalog.py).

## Deployment and security

Read [the environment settings](.env.example) before deploying. Shared deployments need authentication, a unique secret, secure cookies, explicit origins and a migrated database. See [deployment files](deploy/aws) and [security reporting](SECURITY.md). Keep credentials and real prompts out of public issues.

## Contribute

Found a case where a small edit produces a large patch? [Open an issue](https://github.com/anshikaeidetic/byte-gateway/issues/new/choose) with a synthetic example, expected behavior and actual result. Contributions to [the API](apps/api), [the console](apps/web) and [the sidecar](engines/byte-gateway) are welcome. Start with [the contributor guide](CONTRIBUTING.md).

## License

[MIT](LICENSE) © 2026 Byte
