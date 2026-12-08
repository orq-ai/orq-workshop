# Setup

!!! abstract "One key, three doors"
    One credential, three doors: the OpenAI-compatible gateway, the native SDK, and the `orq` CLI that also wires your coding agent. Everything in this workshop goes through the same key.

## Starting point

An orq.ai seat in the Buzzo project (invite email), Python 3.11+, [uv](https://docs.astral.sh/uv/), a terminal, this repo cloned.
Command: `make module M=setup`. Time: 30 min.

## Goal

A working `.env`, a green `orq doctor`, one traced call in your workspace, your workspace entities seeded under your prefix.

## Why

The `orq` CLI signs you in, mints the project-scoped key your code uses, and wires your coding agents to the same workspace.

## The one concept to understand first

`orq` is not a wrapper around the API. It signs you in, mints the key your code uses, and connects your coding agents to the gateway, the orq.ai MCP server and the orq.ai skills. Every entity in the workspace is a subcommand. Source: [orq-ai/orq-cli](https://github.com/orq-ai/orq-cli), reference: [CLI docs](https://docs.orq.ai/reference/cli).

## Steps

<div class="steps" markdown>

1. Install the CLI and sign in.
2. Select the Buzzo project, mint a key, set your prefix.
3. Install dependencies, run four checks (3a-3d), seed your entities (3e).
4. Find the trace your first call left.
5. Meet the sample app.

</div>

### Step 1 · Install the CLI and sign in

<!-- termynal -->

```console
$ curl -fsSL https://cli.orq.ai/install.sh | sh
---> 100%
$ orq auth login          # browser sign-in
$ orq status
```

Expected output (abridged):

```text
authenticated: true
active_workspace_key: <your-workspace>
active_project_name: <your-project>
```

Also: `npm install -g @orq-ai/cli` (npm install), `orq update` (latest binary), `orq version` (CLI version and the orq API it was built against; a command in the docs but not in your binary usually means an older build).

### Step 2 · Select the project, mint a key, set your prefix

```bash
$ cd orq-workshop                              # the clone you made before lunch
$ orq switch                                   # pick the Buzzo project from your invite
$ orq setup --local --capability gateway       # writes ORQ_API_KEY to ./.env
$ cp -n .env.example .env.tmp && cat .env.tmp >> .env && rm .env.tmp   # append the remaining settings
```

Then edit `.env`: set `WS_PREFIX=` to the prefix from your invite email (lowercase, e.g. `ws07`) and `ORQ_PROJECT=` to the project name shown by `orq status` (`active_project_name`), replacing the `orq-workshop` default. Entity keys start with your prefix, and `make reset-workspace` deletes only yours.

!!! tip "Already have a key?"
    `cp .env.example .env` and paste your key into `ORQ_API_KEY`.

!!! note "Outside the training only"
    In your own workspace, create a project first: `orq projects create --name orq-workshop`, then `orq switch`. Keep `ORQ_PROJECT=orq-workshop` in `.env`.

### Step 3 · Install, check, seed

Run in order; each proves one layer before the next relies on it.

| Command | Proves | Needs network |
|---|---|---|
| `make setup` (3a) | Python environment | no |
| `make orq-doctor` (3b) | CLI, login, agent wiring | orq.ai API |
| `make test` (3c) | sample app logic | no |
| `make gateway-check` (3d) | one real model call through the gateway | yes |
| `make seed-workspace` (3e) | your workshop entities exist | yes |

#### 3a · `make setup`

```bash
$ make setup
```

`uv sync --all-groups --extra langgraph`: creates `.venv/`, installs the pinned dependencies, copies `.env.example` to `.env` if missing. First run takes a minute.

```text
uv sync --all-groups --extra langgraph
Resolved 194 packages in 24ms
Checked 188 packages in 107ms
```

Check `ORQ_API_KEY` is filled in `.env`.

#### 3b · `make orq-doctor`

```bash
$ make orq-doctor
```

Runs `orq doctor`: YAML with `auth`, `binary`, and `checks[N]`, each `pass`, `warn`, `info` or `fail`. Only `fail` blocks you; `warn` and `info` mean an agent is detected but not wired.

```text
orq doctor
auth:
  active_workspace_key: orq-research
  source: session-file
  status: authenticated
  user_email: you@example.com
binary:
  api_version: 4.17.17
  name: orq
  version: 12.7.5
checks[16]:
  -
    id: session_file
    message: Session file loaded
    status: pass
  ...
```

```bash
$ orq doctor | grep -c "status: fail"     # 0 on a healthy machine
$ orq doctor | grep -B3 "status: fail"    # the message of every failing check
```

Needed today: `auth.status: authenticated`. A `coding_agent_*` failure only matters if you use that agent.

#### 3c · `make test`

```bash
$ make test
```

`pytest -q` on the refund agent's three tools (`lookup_order`, `get_policy`, `issue_refund`) against an in-memory order store. No model, no orq.ai.

```text
uv run pytest -q
.....                                                                    [100%]
24 passed in 0.9s
```

#### 3d · `make gateway-check`

```bash
$ make gateway-check
```

Runs [`app/gateway_check.py`](https://github.com/orq-ai/orq-workshop/blob/main/app/gateway_check.py): one refund turn ("Hi, I want a refund for order ord_a1, I changed my mind.") through the orq.ai Gateway with your key. The gateway returns an `x-orq-trace-id` header on every model call. The script asserts a trace id came back and `lookup_order` was called. The trace id is the last model call of the turn; earlier calls are separate traces.

```text
── Step 1 · One refund turn through the gateway ───────
model    : openai/gpt-6-luna
question : Hi, I want a refund for order ord_a1, I changed my mind.
answer   : Your refund of €24.99 has been issued to the original payment method. It should arrive within 5–7 bu…
tools    : lookup_order → get_policy → issue_refund
trace    : 2e3d6942bbbbd4d48e95f8bcf600b4ad
verdict  : OK, the call went through orq and the model called lookup_order
next     : search the trace id in https://my.orq.ai/traces; expect the last model call with cost, tokens and latency
```

`OK` means environment, credentials, app and gateway work. Sample output from an earlier run; your answer and trace id differ. If not:

| Symptom | Cause | Fix |
|---|---|---|
| `ORQ_API_KEY is empty` | `.env` not filled | `orq setup --local --capability gateway`, or paste a key from **Settings > API Keys** (**+ Secret key**) |
| `401` from the router | wrong or stale key in `.env` | `.env` beats your shell: check that file, not `echo $ORQ_API_KEY`; "API key is not valid for this workspace" means the key is from another workspace |
| chat rules print `skipped` in `make seed-workspace` | `ORQ_API_KEY` exported in your shell | `unset ORQ_API_KEY`; keep the key in `.env` only |
| `404 Model ... not found` | `MODEL` in `.env` is not enabled in the workspace | enable it under **Models**, or set `MODEL=openai/gpt-6-luna` |
| `no x-orq-trace-id header` | `ORQ_BASE_URL` is not orq.ai | `ORQ_BASE_URL=https://my.orq.ai` in `.env` |
| `400 ... reasoning_effort` on a tools call | a GPT-5.x model on `/chat/completions` | the app uses `/responses`; on chat completions set `reasoning_effort: "none"` |

#### 3e · `make seed-workspace`: every entity the modules expect

```bash
$ make seed-workspace
```

Runs `app/refund_agent/entities.py seed`: dataset, knowledge base, evaluators, tools, managed agents, alert, annotation queue, review dataset, each with your `WS_PREFIX` (examples write `ws-`; read it as yours). Idempotent: run it again any time. Later modules need it. `make reset-workspace` deletes everything with your prefix.

```text
uv run python -m app.refund_agent.entities seed
── Seed · create every workshop entity ────────────────
dataset  : 01M2... (ws-refund-eval)
kb       : 01M2... (ws-refund-policy)
guard    : 01M2... (ws-refund-limit-guard)
judge    : 01M2... (ws-refund-policy-judge)
tools    : ws-lookup_order, ws-issue_refund, ws-get_policy (code tools: orq runs them)
agent    : ws-refund-agent
...
```

### Step 4 · Look at the trace

Open **Traces** in the Studio, paste the trace id in the search box: the last model call of the turn with cost, tokens and latency, and no instrumentation code in the app.

### Step 5 · Meet the sample app

```text
app/refund_agent/
  tools.py     lookup_order, issue_refund, get_policy   (the model emits JSON, this file runs it)
  agent.py     run_turn(messages) -> messages           (no hidden state: items in, items out)
  config.py    every setting comes from .env
app/data/
  orders.json  10 orders, some with traps (over-limit, post-window, refunded, PII in notes)
  kb/*.md      the refund policy, later a knowledge base
```

Read [`app/refund_agent/agent.py`](https://github.com/orq-ai/orq-workshop/blob/main/app/refund_agent/agent.py). It is 90 lines. It is the whole agent.

### Optional · Chat with it in a browser

```bash
$ make agent-chat-ui        # http://127.0.0.1:8002
```

Same `chat()` behind a web page, with a **trace** link per answer ([features](https://github.com/orq-ai/orq-workshop/blob/main/web/README.md)).

## With your coding agent

Start the agent you picked in the session page (Claude Code on `--subscription`, or OpenCode or Codex on `openai/gpt-6-luna`):

```bash
$ orq launch claude --subscription     # or: orq launch opencode --model openai/gpt-6-luna
```

Paste `agent_prompt.md`:

<blockquote class="agent-prompt-frame" markdown>
Read AGENTS.md and app/refund_agent/agent.py. Run `make gateway-check`. Explain in five lines what happened, which tool calls the model made, and where the trace id came from. Then use the orq.ai MCP `list_traces` tool to find that trace and tell me its total cost.
</blockquote>

## Done when

- [ ] `orq doctor` has no `status: fail`
- [ ] `make gateway-check` prints `OK` and a trace id
- [ ] You found that trace in the Studio
- [ ] `make seed-workspace` ran under your prefix
- [ ] You can say what `run_turn` returns

## Gotchas

- Model ids are `provider/model`; `gpt-6-luna` alone returns `400 invalid model format`.
- `orq launch` without `ORQ_API_KEY` mints a one-hour token that cannot refresh mid-session: `source .env` first.

## End state

A working `.env`, a green `orq doctor`, one traced call, your entities seeded. Next: [Coding agents](https://orq-ai.github.io/orq-workshop/modules/coding-agents/).

## Official docs

- [orq.ai CLI reference](https://docs.orq.ai/reference/cli)
- [OpenAI-compatible API](https://docs.orq.ai/ai-gateway/features/openai-compatible-api)
- [Traces](https://docs.orq.ai/ai-studio/observability/traces)
