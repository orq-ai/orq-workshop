# December 9th Session

The day runs 09:00 to 17:30. In the morning the trainer shows each component of Orq in the Studio, and before lunch you try them yourself in the Studio. After lunch you set up the CLI and use the same components from the CLI, the MCP server and your coding agent. Each linked module has its steps, and the module's `Done when` list tells you when you're finished.

Before the afternoon: get your API key and seat prefix from the onboarding site, then clone this repo.

Coding agent: the training workspace pays for OpenAI models only. Pick one:

- Claude Code on your own Claude subscription. Orq traces the calls, and your subscription pays for them:

    ```bash
    orq launch claude --subscription -- -p "Reply with the single word ok"
    ```

- [OpenCode](https://opencode.ai) or [Codex](https://github.com/openai/codex) on an OpenAI model, billed to the workspace:

    ```bash
    orq launch opencode --model openai/gpt-6-luna -- run "Reply with the single word ok"
    ```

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
| 13:00–13:30 | 30 | [Set up: one key, three doors; make seed-workspace under your own prefix](../modules/setup.md) | `make module M=setup` | A working `.env`, a green `orq doctor`, one traced call in your workspace |
| 13:30–13:50 | 20 | [Orq from your coding agent: CLI, MCP server, skills](../modules/coding-agents.md) | `make module M=coding-agents` | A dry-run of every file `orq connect` would touch, the exact env `orq launch` injects, the list of skills that ship in the CLI, one coding-agent session visible as traces with its cost, and a checklist to repeat this in your own repo |
| 13:50–14:15 | 25 | [Tracing: identity and client metadata on every call](../modules/tracing.md) | `make module M=tracing` | Traces you can search by customer and conversation, one trace that reads `refund_turn -> tool -> llm`, a framework traced over OpenTelemetry, and one human rating on an answer. Five steps, one changed line each |
| 14:15–14:35 | 20 | [MCP gateway from code (trainer demo)](../modules/mcp-gateway.md) | `watch: the trainer runs make module M=mcp-gateway` | one gateway in front of an external MCP server (DeepWiki here; Orq MCP, Linear, Tavily or Context7 work the same) and an allow-list per caller |
| 14:35–15:10 | 35 | [Managed agents](../modules/managed-agents.md) | `make module M=managed-agents` | The refund agent invoked through the Responses API from Python, curl and the CLI, with orq running its tools, a function-tool twin whose tools your code runs, streamed, carrying variables and metadata, continued across turns, tool calls steered with `tool_choice`, given memory, versioned and pinned by `@version` |
| 15:10–15:25 | 15 | Break |  |  |
| 15:25–15:45 | 20 | [Smart routing: trying the new model without a deploy](../modules/smart-routing.md) | `make module M=smart-routing` | A Smart Router `ws-refund-router` the refund agent calls by reference, traces that show which model it picked and why, and a routing rule that redirects cheap-tier traffic to `gpt-6-luna` |
| 15:45–16:10 | 25 | [Evaluators and experiments: A/B two models on the same rows](../modules/evaluators-and-experiments.md) | `make module M=evaluators-and-experiments` | Two evaluators invoked from code and from the CLI, the `ws-refund-eval` dataset, and an Experiment run in the Studio comparing the fixed and the vulnerable instructions |
| 16:10–17:15 | 65 | Build: a portal agent with client metadata, a budget and an MCP tool; first pick managed (loop in Orq) or self-hosted (loop in your code) |  | a first version of their own agent, traced per client, and a reason for where its loop runs |
| 17:15–17:30 | 15 | Wrap-up, backlog, next steps |  |  |
| after | optional | [Optional: simulation, if time is left or as homework](../modules/simulation.md) | `make module M=simulation` | Four simulation runs as Experiments and in the local dashboard, a managed agent the built-in target can test (and a replay of one saved case against it), and one honest surprise about judges |

Total: 510 min.

