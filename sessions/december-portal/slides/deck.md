---
marp: true
theme: orq
paginate: true
footer: "orq.ai workshop · github.com/orq-ai/orq-workshop"
---

<!-- _class: lead -->

# Orq for an agent platform team

Wednesday 9 December 2026

---

## Today

- Morning: the components. Gateway, observability, agents, MCP, governance, quality
- Afternoon: the same components from the CLI, MCP and your coding agent
- Last block: your own portal agent, traced per client

---

## Set up

```bash
npm install -g @orq-ai/cli
orq auth login
git clone https://github.com/orq-ai/orq-workshop && cd orq-workshop
orq setup --local --capability gateway
make setup && make doctor && make smoke
```
