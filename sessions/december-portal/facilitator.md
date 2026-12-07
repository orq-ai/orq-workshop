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
- [ ] Participants invited as users (emails from the customer contact) and have logged in once. From an admin session: `orq users list -o json` for the team and role ids, then `orq users create <team-id> --emails a@x --emails b@x --roles <role-id>`; this sends the welcome emails
- [ ] Annotations `rating` (categorical: `good`, `bad`) and `defects` (multi-select) created in the Studio, for the tracing module
- [ ] A Management Key with Budgets permission for the budgets-and-keys demo, kept out of the repo
- [ ] `MCP_SERVER_URL` set to a public deploy of `app/mcp_server.py`, or left empty for the DeepWiki stand-in
- [ ] At least one participant has admin rights, or budgets-and-keys stays a demo
- [ ] An API key with workspace-wide access for the mcp-gateway module (project-scoped keys get 403)
- [ ] Provider access checked for the models used in smart-routing and evaluators
- [ ] Each participant ran `make doctor && make smoke`, and has one of Claude Code, OpenCode, Pi or Codex installed for coding-agents
- [ ] `make seed-workspace` under each participant's `WS_PREFIX` in the setup block, then `make generate-traffic` before the afternoon
- [ ] Ask whether they bring a real tool or connector for the build block; if not, build on the refund tools

## What to cut when the room runs slow

1. Simulation: give its 30 minutes to the build block.
2. Smart routing: show the routing rule only, skip the Smart Router step.

## After the session

- [ ] Send the run-of-show and module links
- [ ] Backlog from the wrap-up, owned by the customer
