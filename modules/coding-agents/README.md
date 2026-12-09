# Coding agents

!!! abstract "Your workspace from a coding agent"
    The same gateway, MCP server and skills you used from Python all day are one command away from Claude Code, OpenCode, Pi and Codex. A coding-agent session is just another traced, budgeted client of your workspace.

## Starting point

Done: [Setup](https://orq-ai.github.io/orq-workshop/modules/setup/).
Also: Claude Code, OpenCode or Codex installed.
Command: `make module M=coding-agents`. Time: 20 min.

## Goal

A dry-run of every file `orq connect` would touch, the exact env `orq launch` injects, the skills that ship in the CLI, one coding-agent session visible as traces with its cost, and a checklist to repeat this in your own repo.

## Why

Every module ends with "With your coding agent". This one explains what that line does. A coding-agent session is a traced, budgeted client like any other, so budgets and identities apply to developers too.

## The one concept to understand first

`orq` wires a coding agent through capabilities (below) with one of two lifetimes: `launch` (this session only) or `connect` (permanent).

![Diagram: how orq.ai wires a coding agent. On your machine, orq launch or orq connect writes gateway, skills and mcp wiring into the coding agent (Claude Code, OpenCode, Codex or Pi) and links the 14 bundled skills into its skills directory; the agent then sends its model calls to the orq.ai Gateway, which records them as messages.anthropic traces grouped by session id with cost, and talks to the orq.ai MCP server at /v2/mcp over OAuth.](assets/coding-agent-wiring.png)

| Capability | What it does | Needs a credential |
|---|---|---|
| `gateway` | Writes a provider entry into the agent's own config so its model calls go through `https://my.orq.ai/v3/...` | yes |
| `skills` | Links the orq.ai skills (they ship inside the CLI binary) into the skills directory the agent reads | no |
| `otel` | Installs a trace plugin so the session is traced (only where the agent has a plugin mechanism) | no |
| `mcp` | Registers `https://my.orq.ai/v2/mcp` as `orq-workspace` in the agent's MCP config; the agent logs in over OAuth | no |

`orq launch <agent>` applies them for one session and leaves nothing on disk. `orq connect [agent...] [capability...]` writes them permanently; `--local` puts `mcp` and `skills` in the current project, `gateway` and `otel` stay machine-wide. `orq disconnect` removes exactly what `connect` wrote.

## Steps

[`modules/coding-agents/run.py`](https://github.com/orq-ai/orq-workshop/blob/main/modules/coding-agents/run.py) runs every `--dry-run` command below with the key redacted. `make module M=coding-agents` prints steps 1 to 4 of its output, which map to README steps 1, 2, 3 and 5. Nothing writes to `~/.orq`, `~/.claude` or an agent config unless you drop `--dry-run`.

### Step 1 · What is wired, and what `--local` would change

```bash
$ orq connect --status
```

Sample from an earlier run; your list differs (it shows what is installed and wired on your machine).

```text
     AGENT  CAPABILITY  LOCATION
  ✓  omp    gateway     ~/.omp/agent/models.yml

- detected but not wired: claude, codex, opencode, kimi, kilo, pi. Run `orq connect claude codex opencode kimi kilo pi` to wire them
```

Claude Code has no `gateway` row: it is configured through env vars, so only `launch` can route it. Now ask what a project-local wiring would touch, for the agent you use:

```bash
$ orq connect claude --local --dry-run     # or opencode, codex, pi
```

Sample for all four (paths from another machine):

```text
! --local scopes mcp and skills only: gateway and otel are machine-wide either way
- dry run — files that would change, nothing written
- claude   gateway   no gateway provider config for this agent
- claude   mcp       ~/conductor/workspaces/orq-workshop/djibouti/.mcp.json
- claude   otel      ~/.claude/settings.json  (installs orq-trace@orq-claude-plugin)
- claude   skills    ~/conductor/workspaces/orq-workshop/djibouti/.claude/skills

! --local scopes mcp and skills only: gateway and otel are machine-wide either way
- dry run — files that would change, nothing written
- opencode gateway   ~/.config/opencode/opencode.json
- opencode mcp       ~/conductor/workspaces/orq-workshop/djibouti/opencode.json
- opencode otel      no plugin mechanism in this agent to trace sessions with
-          skills    ~/conductor/workspaces/orq-workshop/djibouti/.agents/skills

! --local scopes mcp and skills only: gateway and otel are machine-wide either way
- dry run — files that would change, nothing written
- pi       gateway   ~/.pi/agent/models.json
- pi       mcp       no MCP support in this agent
- pi       otel      no plugin mechanism in this agent to trace sessions with
-          skills    ~/conductor/workspaces/orq-workshop/djibouti/.agents/skills

! --local scopes mcp and skills only: gateway and otel are machine-wide either way
- dry run — files that would change, nothing written
- codex    gateway   ~/.codex/orq.config.toml
- codex    mcp       ~/conductor/workspaces/orq-workshop/djibouti/.codex/config.toml
- codex    otel      no plugin mechanism in this agent to trace sessions with
-          skills    ~/conductor/workspaces/orq-workshop/djibouti/.agents/skills
```

Where each agent reads its project config:

| Agent | MCP | Skills |
|---|---|---|
| Claude Code | `.mcp.json` | `.claude/skills` |
| Codex | `.codex/config.toml` | `.agents/skills` |
| OpenCode | `opencode.json` | `.agents/skills` |
| Pi | none (no MCP client) | `.agents/skills` |

Without `--local` the same command writes to `~/.claude.json`, `~/.codex/config.toml`, `~/.agents/skills` and `~/.claude/skills`.

### Step 2 · What `orq launch` injects

!!! note "This workspace pays for OpenAI models only"
    Claude Code runs on Anthropic models through the gateway; `--model openai/gpt-6-luna` fails with `400 Model ... cannot be used with caller-provided anthropic credentials`. Pick one:

    - `orq launch claude --subscription`: your Claude login pays, orq.ai still traces every call.
    - `orq launch opencode --model openai/gpt-6-luna` or `orq launch codex --model openai/gpt-6-luna`: billed to the workspace.

    ```bash
    $ orq launch opencode --model openai/gpt-6-luna -- run "Reply with the single word ok"
    > build · openai/gpt-6-luna
    ok
    ```

The dry-run below is the plain `claude` route (no `--subscription`), recorded with Anthropic model ids; yours differs.

```bash
$ orq launch claude --dry-run
```

Expected output:

```text
binary: claude
args:   --mcp-config <session tempdir>/mcp.json
env:
  ANTHROPIC_API_KEY=
  ANTHROPIC_AUTH_TOKEN=<redacted>
  ANTHROPIC_BASE_URL=https://my.orq.ai/v3/anthropic
  ANTHROPIC_DEFAULT_HAIKU_MODEL=anthropic/claude-haiku-5-5
  ANTHROPIC_DEFAULT_OPUS_MODEL=anthropic/claude-opus-5
  ANTHROPIC_DEFAULT_SONNET_MODEL=anthropic/claude-sonnet-5-5
  CLAUDE_CODE_ENABLE_TELEMETRY=1
  ORQ_API_KEY=<redacted>
  ORQ_CONFIG_PATH=<session tempdir>/orq-config.json
  ORQ_SERVER=https://my.orq.ai
  ORQ_TRACE_PROFILE=orq-launch
  OTEL_EXPORTER_OTLP_ENDPOINT=https://my.orq.ai/v2/otel
  OTEL_EXPORTER_OTLP_HEADERS=Authorization=Bearer <redacted>
  OTEL_EXPORTER_OTLP_PROTOCOL=http/json
  OTEL_LOGS_EXPORTER=otlp
  OTEL_METRICS_EXPORTER=otlp
  OTEL_TRACES_EXPORTER=none
tempdir: <session tempdir>
note:   a real run loads the orq-trace plugin for the session with --plugin-dir, or uses your installed copy if claude has one enabled
note:   a real run links 14 skills into <REPO>/.claude/skills for the session and removes them on exit
Warning: gateway routing sends this session's model calls through the orq.ai AI Router; usage bills to the workspace this API key belongs to, not your Claude subscription
Warning: gateway routing records each model call twice, once in the AI Router and once in the session trace, so summed costs across both double-count; pass --no-otel to keep one copy
```

| Variable | Value | Why |
|---|---|---|
| `ANTHROPIC_BASE_URL` | `https://my.orq.ai/v3/anthropic` | the gateway's Messages endpoint |
| `ANTHROPIC_AUTH_TOKEN` | your orq.ai key | auth |
| `ANTHROPIC_API_KEY` | empty on purpose | a value makes Claude Code bypass the gateway |
| `OTEL_*`, telemetry | the gateway's OTEL endpoint | session traces (hence the double-count warning) |

MCP is not in the env: `args` carries `--mcp-config` pointing at a temp file, which is how `launch` adds `orq-workspace`.

```bash
$ orq launch opencode --dry-run
```

```text
binary: opencode
args:   
env:
  OPENCODE_CONFIG_CONTENT={"$schema":"https://opencode.ai/config.json","provider":{"orq":{"npm":"@ai-sdk/openai-compatible","name":"Orq AI Gateway","options":{"apiKey":"<redacted>","baseURL":"https://my.orq.ai/v3/router"},"models":{"alibaba/qwen3.5-27b":{"name":"alibaba/qwen3.5-27b"},"alibaba/qwen3. ... (9409 more chars)
  ORQ_API_KEY=<redacted>
  ORQ_SERVER=https://my.orq.ai
note:   a real run links 14 skills into /Users/arian/conductor/workspaces/orq-workshop/djibouti/.agents/skills for the session and removes them on exit
Note: ORQ_API_KEY may not belong to the workspace 'orq auth login' selected; the key wins. Pass --model against that workspace's catalog, or re-run 'orq setup' to mint a key for the one you logged into.
```

OpenCode gets its provider config through one env var, with the model list from your workspace's enabled catalog. Codex gets `-c model_provider=orq ... wire_api=responses` flags instead. Either way every model call is a trace with tokens, latency and cost, and budgets and rate limits apply ([CLI reference](https://docs.orq.ai/reference/cli)).

### Step 3 · The skills that ship in the CLI

The binary bundles the skills; they are symlinked into each agent's skills directory (`~/.orq/materialized-skills.json` lists every link).

```bash
$ make module M=coding-agents     # step 3 lists them from the snapshot
```

```text
── Step 3 · The skills that ship in the CLI ───────────
snapshot : ~/.orq/snapshot/gen-<fingerprint>
    evaluatorq                       Write and run evaluatorq evaluation scripts (Python or TypeScript) for a single agent or d
    orq-analyze-trace-failures       Read production traces, identify what's failing, and build failure taxonomies using open c
    orq-build-agent                  Design, create, and configure orq.ai Agents with tools, instructions, knowledge bases, and
    orq-build-evaluator              Create validated LLM-as-a-Judge evaluators following best practices — binary Pass/Fail jud
    orq-compare-agents               Run cross-framework agent comparisons using evaluatorq from orqkit — compares any combinat
    orq-evaluator-alignment          Align, calibrate, or improve an existing binary Pass/Fail LLM-as-a-judge (orq evaluator) s
    orq-generate-synthetic-dataset   Generate and curate evaluation datasets — structured generation via dimensions-tuples-NL, 
    orq-invoke-deployment            Invoke orq.ai deployments, agents, and models via the Python SDK or HTTP API. Use when a u
    orq-manage-skills                Manage orq.ai Skills (the platform entity, formerly called Snippets) end-to-end — list, ge
    orq-optimize-prompt              Analyze and optimize system prompts using a structured prompting guidelines framework — AI
    orq-red-team                     Invoke the evaluatorq red teaming CLI to run adversarial attacks against deployed agents o
    orq-run-experiment               Create and run orq.ai experiments — compare configurations against datasets using evaluato
    orq-setup-observability          Set up orq.ai observability for LLM applications. Use when setting up tracing, adding the 
    orq-simulate-agent               Run multi-turn agent simulations using evaluatorq's first-class simulation primitives (`si
next     : paste a skill name into your coding agent's prompt, e.g. 'use the orq-setup-observability skill'
```

Fourteen skills, one workflow each. Docs catalog: [orq.ai skills](https://docs.orq.ai/ai-studio/integrations/code-assistants/orq-skills#skills). Start with `orq-setup-observability` in a new repo.

| Skill | What it does |
|---|---|
| `orq-setup-observability` | instrument an app: gateway proxy or OpenTelemetry, `@traced`, trace enrichment |
| `orq-build-agent` | design and create an Agent with tools, instructions, knowledge base, memory |
| `orq-analyze-trace-failures` | read production traces, build a failure taxonomy |
| `orq-build-evaluator`, `orq-evaluator-alignment` | create a Pass/Fail judge; align it to human labels |
| `orq-generate-synthetic-dataset`, `orq-run-experiment` | build an evaluation dataset; run an experiment on it |
| `orq-invoke-deployment` | call a deployment, agent or model via SDK or HTTP |
| `evaluatorq`, `orq-compare-agents`, `orq-simulate-agent`, `orq-red-team` | evaluation scripts, framework comparisons, multi-turn simulation, adversarial attacks |
| `orq-manage-skills`, `orq-optimize-prompt` | platform Skills; rewrite a system prompt |

Claude Code only: the `/orq:*` slash commands come from the plugin (`claude plugin marketplace add orq-ai/assistant-plugins`, then `claude plugin install orq-skills@orq-claude-plugin`), not the CLI. Use the plugin or `orq connect` for MCP, not both, or the server is registered twice.

### Step 4 · The orq.ai MCP server, by hand

`orq connect` and `orq launch` register `https://my.orq.ai/v2/mcp` under the name `orq-workspace`. Any MCP client can do the same:

```bash
$ claude mcp add --transport http orq https://my.orq.ai/v2/mcp                                   # OAuth, sign in on first use
$ claude mcp add --transport http orq https://my.orq.ai/v2/mcp --header "Authorization: Bearer ${ORQ_API_KEY}"
$ codex mcp add orq-workspace --url https://my.orq.ai/v2/mcp --bearer-token-env-var ORQ_API_KEY
```

The docs list 38 tools in 11 categories (agents, analytics, datasets, deployments, evaluators, experiments, models, search, skills, traces, workspace): [Available Tools](https://docs.orq.ai/ai-studio/integrations/code-assistants/orq-mcp#available-tools).

This is orq.ai's own MCP server, for coding assistants. It is not the MCP gateway you see at 14:15, which re-exposes third-party MCP servers to agents.

### Step 5 · A coding session is a set of traces

Run your agent once, then list sessions (output step 4):

```bash
$ orq launch claude --subscription -- -p "Reply with the single word ok"   # or your OpenCode/Codex line from step 2
$ make module M=coding-agents     # step 4
```

`run.py` step 4 only matches `messages.anthropic` spans. A run on OpenAI (OpenCode, Codex) shows `sessions : 0` there; use the Studio instead: **Traces**, filter model `openai/gpt-6-luna`, or `orq traces search --from 1h --to now`.

Sample from an earlier run (ids and costs differ):

```text
── Step 4 · Coding-agent sessions as traces ───────────
sessions : 4 in the last 24h
session  : <trace-id>  calls=1 model=gpt-6-luna tokens=1133 cached=0 cost=$0.0001
query    : orq traces query-oql --from 24h --to now --oql 'fetch traces | filter session_id == "<trace-id>"'
session  : <trace-id>  calls=1 model=gpt-6-luna tokens=871 cached=0 cost=$0.0001
query    : orq traces query-oql --from 24h --to now --oql 'fetch traces | filter session_id == "<trace-id>"'
session  : <trace-id>  calls=1 model=gpt-6-luna tokens=777 cached=0 cost=$0.0001
query    : orq traces query-oql --from 24h --to now --oql 'fetch traces | filter session_id == "<trace-id>"'
session  : <trace-id>  calls=1 model=gpt-6-luna tokens=1203 cached=1099 cost=$0.0000
query    : orq traces query-oql --from 24h --to now --oql 'fetch traces | filter session_id == "<trace-id>"'
next     : open https://my.orq.ai/traces and filter by model openai/gpt-6-luna
```

One earlier Claude session, call by call:

```bash
$ orq traces query-oql --from 24h --to now --oql 'fetch traces | filter session_id == "45561444-0188-4a37-b50c-483de2e28e6c"' -o json \
    | jq -r '.search.data[] | [.trace_id, .name, .cost.total, .usage.prompt_tokens, .usage.completion_tokens] | @tsv'
```

```text
36e372a44a60f2c4a745c4f4d933b877	messages.anthropic	0.0183379	66169	65
eaa1e73e096dc8913d41486379d8c3fa	messages.anthropic	0.0160852	64234	99
5a6442d80dec93921355ba3024850f70	messages.anthropic	0.108361	43348	7
d2ac649ee129cf82cc08178feff8bfd0	messages.anthropic	0.160754	63258	261
```

Four model calls, one `session_id`, thirty cents for three lines of text. In the Studio, the most expensive call is almost all `cache_write_cost`: the first turn writes the 63k-token system prompt and tool catalog into the prompt cache, later turns read it back at a tenth of the price. `orq.coding_assistant.session_id` is what the Studio groups on. Codex sends a stable session id per run and is grouped the same way ([docs](https://docs.orq.ai/ai-studio/integrations/code-assistants/codex)); not verified in this workspace.

### Step 6 · Apply it to your own repo

The [wrap-up page](https://orq-ai.github.io/orq-workshop/start/wrap-up/) takes your own repository around the loop once, with the skills above. Checklist for your repo: `orq connect --local --dry-run`, then `orq connect --local`, then paste `orq-setup-observability`.

## With your coding agent

```bash
$ orq launch claude --subscription     # or: orq launch opencode --model openai/gpt-6-luna
```

Paste `agent_prompt.md`:

<blockquote class="agent-prompt-frame" markdown>
Read AGENTS.md. Run `orq connect --status`. Then use the setup-observability skill on this repo and tell me the three changes you would make, without applying them. For each change say which file, why, and what it adds to the trace (metadata, thread, identity, span names). End with the `orq traces search` command I would run to verify the first change worked.
</blockquote>

## Done when

- [ ] `orq connect --status` lists the agent states, and you can say which file `--local` would write for yours
- [ ] You saw the env `orq launch --dry-run` injects (gateway base URL, empty `ANTHROPIC_API_KEY`)
- [ ] You know the skill to paste first in a new repo
- [ ] Your session shows as traces with a cost (Studio or step 4)

## Gotchas

- `orq launch` without `ORQ_API_KEY` mints a one-hour token from the login session; it cannot refresh mid-session. Export the key for long sessions.
- With the repo key exported you see `Note: ORQ_API_KEY may not belong to the workspace 'orq auth login' selected; the key wins.` That is the expected message when the CLI login and the project key differ. The key decides where the traces go.
- The `claude` binary is what `orq launch` runs; a shell alias with `--dangerously-skip-permissions` does not apply. For headless runs pass the agent's own flags after `--`, for example `--allowedTools "Bash(orq doctor:*)"`.
- `orq traces search` and `query-oql` need both `--from` and `--to`; relative values (`24h`, `now`) work.
- `orq traces conversation <id>` may omit message bodies for Claude Code turns: the gateway stores the Messages request without them. Use `list-spans` or the Studio for the content.
- The 401 warning in `orq launch opencode --dry-run` (`Could not fetch enabled models`) means the shell's `ORQ_API_KEY` belongs to another workspace. `launch` falls back to a default model and still runs.

More, including SDK and CLI version notes: [Known issues](https://orq-ai.github.io/orq-workshop/reference/known-issues/).

## Go further

`ANTHROPIC_CUSTOM_HEADERS=$'X-ORQ-METADATA-REPO: acme-api\nX-ORQ-METADATA-TICKET: PROJ-123'` tags every Claude Code request with metadata, since the agent cannot change the request body. Combine it with a per-identity budget from the budgets-and-keys module and you have a spend cap per developer.

## End state

The wiring, the launch env, the skills and one traced session. Next: [Tracing](https://orq-ai.github.io/orq-workshop/modules/tracing/).

## Official docs

- [orq.ai CLI reference](https://docs.orq.ai/reference/cli)
- [Claude Code](https://docs.orq.ai/ai-studio/integrations/code-assistants/claude-code)
- [OpenCode](https://docs.orq.ai/ai-studio/integrations/code-assistants/opencode)
- [Codex](https://docs.orq.ai/ai-studio/integrations/code-assistants/codex)
- [orq.ai MCP server](https://docs.orq.ai/ai-studio/integrations/code-assistants/orq-mcp)
- [orq.ai skills](https://docs.orq.ai/ai-studio/integrations/code-assistants/orq-skills)
- [Anthropic Messages API on the gateway](https://docs.orq.ai/ai-gateway/features/anthropic-messages-api)
