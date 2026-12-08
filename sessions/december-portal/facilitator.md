# Facilitator notes · December Portal, on site, Wed 9 Dec 2026

Local sources (gitignored, in `.context/`): `december-portal-prep-notes.md` (prep call 4 Dec). The deck is a pptx kept outside this repo, built from the Workshop Master Deck; slide numbers below are from the Buzzo deck (`buzzo-training.pptx`, 9 Dec order).

## The order, and why

Components first, interfaces second. The CLI and MCP server reach the same objects as the Studio (agents, tools, routers, budgets, traces, evaluators), so once the objects are clear every command maps onto one. The morning is slides plus short Studio demos, then 40 minutes to try the same objects in the Studio themselves. The CLI, the MCP server and coding agents start after lunch, with the setup module.

This group is AI-forward and asked for headless-first. Keep each morning block short, demo live, and skip LLM basics and model parameters.

Failure analysis is dropped. The evaluators module runs on the seeded `ws-refund-eval` data, so it does not need the taxonomy from failure analysis.

## Reuse map (deck slide numbers)

- Welcome: 9 (centrally governed, decentrally delivered), 13-15 (tool calling), 17 (client-portal agent example).
- Gateway and smart router: 18 (gateway pillar), 19 (Smart Router), 22 (models, December 2026).
- Observability: 33.
- Agents: 37 (tool descriptions), 38 (design rules of thumb), 42 (single vs multi-agent), 43 (managed vs self-hosted: who runs the loop).
- MCP: 44 (MCP Gateway).
- Governance: 45 (governance pillar), 46 (budgets and keys), 47 (external customers: identity and budget per customer).
- Quality: 49 (testing pyramid), 50 (runtime controls), 51 (guardrails vs evaluators), 53 (experiment do's and don'ts).
- Studio hands-on: 58. Afternoon evaluator exercise: 59.
- Backup: 106 (eight risks, eight owners), 128-129 (OWASP).

## Before the session

- [ ] Dedicated workspace created in the Studio (the CLI has no create command); trainer is admin
- [ ] Participants invited through the onboarding site (one shared project, `Default Project`, and one `WS_PREFIX` seat each), or by hand: `orq users list -o json` for the team and role ids, then `orq users create <team-id> --emails a@x --roles <role-id>`. Each has logged in once
- [ ] Models enabled (latest generation only): `openai/gpt-6-luna` (agent, judge, simulator, sidekick, routing-rule target), `openai/gpt-6.1-terra` and `openai/gpt-6.2-sol` (advisor, smart-routing pool), `openai/gpt-6.2-astra` (smart-routing pool), `openai/gpt-6-luna` again for coding-agents (OpenCode or Codex; Claude Code runs with `--subscription` on the participant's own login, so no Anthropic model needs to be enabled), `openai/text-embedding-3-large` (knowledge base), `orq/decider-4b` (classifier). Enable with `orq models list -o json` for the record `id`, then `orq models enable --model-id <id> < /dev/null`
- [ ] Annotations `rating` (single select: `good`, `bad`) and `defects` (multi select: `incompleteness`, `hallucination`, `policy_violation`, `wrong_tool_use`, `tone`) exist; the seed does not create them and the API 404s on unknown keys. A new workspace ships `rating`; create `defects` in the Studio or with `orq request POST /v2/human-evals` (the body needs a ULID `id`, `workspace_id`, and an `id` and `icon` on every option, or it 400s)
- [ ] A Management Key with Budgets, API key and Management key write access for the budgets-and-keys demo, kept out of the repo
- [x] mcp-gateway is a trainer demo (decided 2026-12-08), run with the trainer's workspace-wide key; participants' project-scoped keys get 403 on MCP servers and gateways. `MCP_SERVER_URL` stays empty, so the module registers DeepWiki (public, no auth). Talk track: the upstream can be any external MCP server (orq.ai's own MCP, Linear, Tavily, Context7); the gateway's allow-list is the point, not the refund tools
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
