# Facilitator notes · December Portal, on site, Wed 9 Dec 2026

Local sources (gitignored, in `.context/`): `december-portal-prep-notes.md` (prep call 4 Dec). The deck is a pptx kept outside this repo, built from the Workshop Master Deck; slide numbers below are from that deck before trimming.

## The order, and why

Components first, interfaces second. The CLI and MCP server reach the same objects as the Studio (agents, tools, routers, budgets, traces, evaluators), so once the objects are clear every command maps onto one. The morning is slides plus short Studio demos; nobody types until the setup module before lunch.

This group is AI-forward and asked for headless-first. Keep each morning block short, demo live, and skip LLM basics and model parameters.

Failure analysis is dropped. The evaluators module runs on the seeded `ws-refund-eval` data, so it does not need the taxonomy from failure analysis.

## Reuse map (deck slide numbers)

- Welcome: 8 (centrally governed, decentrally delivered), 93 (gateway pillar).
- Gateway and smart router: 93.
- Observability: 94.
- Agents: 80 (tool descriptions), 81 (design rules of thumb), 85 (single vs multi-agent).
- Governance: 96.
- Quality: 49 (testing pyramid), 51 (runtime controls), 52 (guardrails vs evaluators), 54 (experiment do's and don'ts).
- Backup: 104 (eight risks, eight owners), 127-128 (OWASP).

## Before the session

- [ ] Dedicated workspace created in the Studio (the CLI has no create command); trainer is admin
- [ ] Participants invited through the onboarding site (one project and one `WS_PREFIX` seat each), or by hand: `orq users list -o json` for the team and role ids, then `orq users create <team-id> --emails a@x --roles <role-id>`. Each has logged in once
- [ ] Models enabled: `openai/gpt-6-luna` (agent, judge, simulator), `openai/text-embedding-3-large` (knowledge base), `openai/gpt-5.6-sol` and `openai/gpt-5.4-nano` (the seeded delegating agent; without them `make seed-workspace` fails), the smart-routing pool (`gpt-5.6-luna`, `gpt-5.4-nano`, `gpt-5.6-terra`, `gpt-5.6-sol`, `anthropic/claude-haiku-5-5`), `anthropic/claude-sonnet-5-5` (coding-agents trace filter). `gpt-5.4-nano` is not in the model catalog of a new workspace (Dec 2026): the seeded delegating agent and the smart-routing rule target need a replacement
- [ ] Annotations `rating` (categorical: `good`, `bad`) and `defects` (multi-select) created in the Studio, for the tracing module; the seed does not create them and the API 404s on unknown keys
- [ ] A Management Key with Budgets, API key and Management key write access for the budgets-and-keys demo, kept out of the repo
- [ ] `MCP_SERVER_URL` set to a public deploy of `app/mcp_server.py`. Left empty, mcp-gateway falls back to DeepWiki, whose tools are not `lookup_order`/`issue_refund`, so the hide-`issue_refund` step loses its point
- [ ] At least one participant has admin rights, or budgets-and-keys and the smart-routing rule step stay demos
- [ ] Decide the key for mcp-gateway: `orq setup --local` in setup mints a project-scoped key, and project-scoped keys get 403 on MCP gateways and rules. Hand out a workspace-wide key for that module, or demo it
- [ ] Tracing step 4 needs the langgraph extras installed (`modules/tracing/langgraph_runner.py`)
- [ ] Each participant ran `make doctor && make smoke`, and has one of Claude Code, OpenCode, Pi or Codex installed for coding-agents
- [ ] `make seed-workspace` under each participant's `WS_PREFIX` in the setup block. `make generate-traffic` is optional (no module here needs it; only for a trace-volume demo)
- [ ] Simulation: warn about a stale `ORQ_API_KEY` exported in the shell (401, "the target was not tested"); `.env` must win
- [ ] Ask whether they bring a real tool or connector for the build block; if not, build on the refund tools

## What to cut when the room runs slow

1. Simulation: give its 30 minutes to the build block.
2. Smart routing: show the routing rule only, skip the Smart Router step.

## After the session

- [ ] Send the run-of-show and module links
- [ ] Backlog from the wrap-up, owned by the customer
