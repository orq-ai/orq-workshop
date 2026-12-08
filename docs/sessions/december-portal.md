# December 9th Session

The day runs 09:00 to 17:30. Morning: the trainer shows each component in the Studio, then you try them yourself. After lunch: you set up the CLI and use the same components from the CLI, the MCP server and your coding agent. Each module has steps and a `Done when` list.

Before 13:00: `git clone https://github.com/orq-ai/orq-workshop`, and keep your seat prefix from the invite email at hand.

## Coding agent

The training workspace pays for OpenAI models only. Pick one and install it before 13:00. After setup step 1 (`orq` installed and signed in), test it:

| Agent | Billed to | Test |
|---|---|---|
| [Claude Code](https://claude.com/claude-code) | your Claude subscription (orq.ai traces it) | `orq launch claude --subscription -- -p "Reply with the single word ok"` |
| [OpenCode](https://opencode.ai) | the workspace | `orq launch opencode --model openai/gpt-6-luna -- run "Reply with the single word ok"` |
| [Codex](https://github.com/openai/codex) | the workspace | `orq launch codex --model openai/gpt-6-luna -- exec "Reply with the single word ok"` |

| Time | Min | Block | You run | You leave with |
|---|---|---|---|---|
| 09:00–09:20 | 20 | Welcome, their platform, Orq as one control layer |  |  |
| 09:20–09:40 | 20 | Gateway and smart router: one endpoint, fallbacks, which model answers |  | where model choice and fallback live, outside the app code |
| 09:40–10:00 | 20 | Observability: traces, identities, metadata per call |  | how a client id on every call becomes per-client cost, logs and dashboards |
| 10:00–10:25 | 25 | Agents: one agent one job, tool descriptions, single vs multi-agent |  |  |
| 10:25–10:40 | 15 | Break |  |  |
| 10:40–11:00 | 20 | MCP servers and the MCP gateway: one tool set, an allow-list per caller |  | which client may see which tool, decided in the gateway |
| 11:00–11:15 | 15 | [Governance: keys, budgets, RBAC (instructor demo)](../modules/budgets-and-keys.md) | `make module M=budgets-and-keys` | A purpose-built API key, an identity for one customer, two budgets that block the third call in a minute, and a clean workspace at the end |
| 11:15–11:35 | 20 | Quality: testing pyramid, guardrails vs evaluators, simulation |  | what blocks, what scores, and how to test an agent before a client sees it |
| 11:35–12:15 | 40 | Hands-on in the Studio: build an agent, chat with it, read its trace, annotate it | `the Studio, no code` | a feel for the objects (agent, tools, trace, annotation) before you drive them from the CLI |
| 12:15–13:00 | 45 | Lunch |  |  |
| 13:00–13:30 | 30 | [Setup: one key, three doors](../modules/setup.md) | `make module M=setup` | A working `.env`, a green `orq doctor`, one traced call in your workspace, your workspace entities seeded under your prefix |
| 13:30–13:50 | 20 | [Coding agents: CLI, MCP server, skills](../modules/coding-agents.md) | `make module M=coding-agents` | A dry-run of every file `orq connect` would touch, the exact env `orq launch` injects, the skills that ship in the CLI, one coding-agent session visible as traces with its cost, and a checklist to repeat this in your own repo |
| 13:50–14:15 | 25 | [Tracing: identity and client metadata on every call](../modules/tracing.md) | `make module M=tracing` | Traces you can search by customer and conversation, one trace that reads `refund_turn -> tool -> llm`, and one human rating on an answer. Steps 1-3 and 5: one changed line each. Step 4 (a framework over OpenTelemetry) is a trainer demo |
| 14:15–14:35 | 20 | [MCP gateway: one allow-list per caller (trainer demo)](../modules/mcp-gateway.md) | `watch: the trainer runs make module M=mcp-gateway` | one gateway in front of an external MCP server (DeepWiki here; Orq MCP, Linear, Tavily or Context7 work the same) and an allow-list per caller |
| 14:35–15:10 | 35 | [Managed agents: Orq runs the loop](../modules/managed-agents.md) | `make module M=managed-agents` | Core path (35 min): the refund agent invoked through the Responses API from Python, curl and the CLI, orq running its tools; variables, metadata, identity and thread on the call; a pinned version called by `@version`. Step 2b (function tools) is trainer talk. Streaming, continuing, `tool_choice`, memory and the CLI twins are optional homework |
| 15:10–15:25 | 15 | Break |  |  |
| 15:25–15:45 | 20 | [Smart routing: try a new model without a deploy](../modules/smart-routing.md) | `make module M=smart-routing` | A Smart Router `ws-refund-router`, and traces that show which model it picked and why. Trainer demo: a routing rule that sends free-tier traffic for `gpt-6.2-sol` to `gpt-6-luna` |
| 15:45–16:10 | 25 | [Evaluators and experiments: A/B two agent versions on the same rows](../modules/evaluators-and-experiments.md) | `make module M=evaluators-and-experiments` | Two evaluators invoked from code and the CLI, the `ws-refund-eval` dataset, and an Experiment (run from code, read in the Studio) comparing the fixed and the vulnerable instructions |
| 16:10–17:15 | 65 | Build: a portal agent traced per client | `client identity, a budget, an MCP tool; managed or self-hosted` | a first version of their own agent, traced per client (filter traces by client id), and one line on why managed or self-hosted |
| 17:15–17:30 | 15 | Wrap-up, backlog, next steps |  |  |
| after | optional | [Optional: simulated customers against your agent](../modules/simulation.md) | `make module M=simulation` | Four simulation runs as Experiments and in the local dashboard, a managed agent the built-in target can test (and a replay of one saved case against it), and one honest surprise about judges |

Total: 510 min.

