# Facilitator notes · December Portal, on site, Wed 9 Dec 2026

Local sources (gitignored, in `.context/`): `december-portal-prep-notes.md` (prep call 4 Dec). The deck is a pptx kept outside this repo, built from the Workshop Master Deck; slide numbers below are from the Buzzo deck (`buzzo-training.pptx`, 9 Dec order).

## The order, and why

Components first, interfaces second. The CLI and MCP server reach the same objects as the Studio (agents, tools, routers, budgets, traces, evaluators), so once the objects are clear every command maps onto one. The morning is slides plus short Studio demos, then 40 minutes to try the same objects in the Studio themselves. The CLI, the MCP server and coding agents start after lunch, with the setup module.

This group is AI-forward and asked for headless-first. Keep each morning block short, demo live, and skip LLM basics and model parameters.

Failure analysis is dropped. The evaluators module runs on the seeded `ws-refund-eval` data, so it does not need the taxonomy from failure analysis.

## Reuse map (deck slide numbers)

The deck follows the schedule: a divider per block, then its slides. Breaks: 23, 39, 46.

- Agenda: 3. Workspace access: 4.
- Welcome: 5 (platform), 6 (centrally governed, decentrally delivered), 7-9 (tool calling), 10 (client-portal agent example).
- Gateway and smart router: 11-14 (gateway pillar, Smart Router, models December 2026).
- Observability: 15-17 (observability pillar, a client id on every call).
- Agents: 18-22 (single vs multi-agent, managed vs self-hosted, tool descriptions, design rules of thumb).
- MCP: 24-25 (MCP Gateway).
- Governance: 26-29 (governance pillar, budgets and keys, external customers).
- Quality: 30-35 (testing pyramid, runtime controls, guardrails vs evaluators, experiment do's and don'ts, simulation).
- Studio hands-on: 36-38.
- Afternoon: 40, then one card per module: setup 41, coding-agents 42, tracing 43, mcp-gateway 44, managed-agents 45, smart-routing 47, evaluators-and-experiments 48. Build 49, wrap-up 50, optional simulation 51.
- Backup from 52: eight risks, eight owners (53), OWASP (54-55), then the rest of the master deck.

## Before the session

- [ ] Dedicated workspace created in the Studio (the CLI has no create command); trainer is admin
- [ ] Participants invited through the onboarding site (one shared project, `Default Project`, and one `WS_PREFIX` seat each), or by hand: `orq users list -o json` for the team and role ids, then `orq users create <team-id> --emails a@x --roles <role-id>`. Each has logged in once
- [ ] Models enabled (latest generation only): `openai/gpt-6-luna` (agent, judge, simulator, sidekick, routing-rule target), `openai/gpt-6.1-terra` and `openai/gpt-6.2-sol` (advisor, smart-routing pool), `openai/gpt-6.2-astra` (smart-routing pool), `openai/gpt-6-luna` again for coding-agents (OpenCode or Codex; Claude Code runs with `--subscription` on the participant's own login, so no Anthropic model needs to be enabled), `openai/text-embedding-3-large` (knowledge base), `orq/decider-4b` (classifier). Enable with `orq models list -o json` for the record `id`, then `orq models enable --model-id <id> < /dev/null`
- [ ] Annotations `rating` (single select: `good`, `bad`) and `defects` (multi select: `incompleteness`, `hallucination`, `policy_violation`, `wrong_tool_use`, `tone`) exist; the seed does not create them and the API 404s on unknown keys. A new workspace ships `rating`; create `defects` in the Studio or with `orq request POST /v2/human-evals` (the body needs a ULID `id`, `workspace_id`, and an `id` and `icon` on every option, or it 400s)
- [ ] A Management Key with Budgets, API key and Management key write access for the budgets-and-keys demo, kept out of the repo
- [x] mcp-gateway is a trainer demo (decided 2026-12-08), participants are Admins and can create gateways and budgets signed in with `orq auth login` (OAuth); their project-scoped API keys get 403 on those endpoints. `MCP_SERVER_URL` stays empty, so the module registers DeepWiki (public, no auth). Talk track: the upstream can be any external MCP server (orq.ai's own MCP, Linear, Tavily, Context7); the gateway's allow-list is the point, not the refund tools
- [x] Participants are invited as Admin. budgets-and-keys and the smart-routing rule step (Step 3) stay trainer demos anyway: in the shared project every seat's rule would match every seat's free-tier traffic
- [ ] Tracing step 4 needs the langgraph extras installed (`modules/tracing/langgraph_runner.py`)
- [ ] Each participant ran `make doctor && make smoke`, and has a coding agent for coding-agents: Claude Code with `orq launch claude --subscription` (their own Claude login pays, orq.ai traces it; works with the Anthropic models disabled in the workspace), or OpenCode or Codex on `openai/gpt-6-luna`
- [ ] `make seed-workspace` under each participant's `WS_PREFIX` in the setup block. `make generate-traffic` is optional (no module here needs it; only for a trace-volume demo)
- [ ] Simulation (optional, after the wrap-up): warn about a stale `ORQ_API_KEY` exported in the shell (401, "the target was not tested"); `.env` must win
- [ ] Ask whether they bring a real tool or connector for the build block; if not, build on the refund tools

## What to cut when the room runs slow

1. Smart routing: show the routing rule only, skip the Smart Router step.

## After the session

- [ ] Send the run-of-show and module links
- [ ] Backlog from the wrap-up, owned by the customer
