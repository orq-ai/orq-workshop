# Smart routing

!!! abstract "Which model answers is a decision"
    This module moves that decision out of the code: a Smart Router picks the model per request, and a routing rule (trainer demo) can override it.

## Starting point

Done: [Setup](https://orq-ai.github.io/orq-workshop/modules/setup/).
Command: `make module M=smart-routing`. Time: 20 min.

## Goal

A Smart Router `ws-refund-router`, and traces that show which model it picked and why. Trainer demo: a routing rule that sends free-tier traffic for `gpt-6.2-sol` to `gpt-6-luna`.

Commands and names here write the default prefix `ws-`. Your entities carry your seat prefix from `.env` (`WS_PREFIX`, e.g. `ws07-`), so swap it in before you paste a command.

## Why

`MODEL=openai/gpt-6-luna` in `.env` is a guess frozen at deploy time. Easy questions overpay on a strong model, hard ones underdeliver on a cheap one. A Smart Router grades each request and picks from a pool. A routing rule sends matching traffic to a fixed model. Both leave a span in the trace.

## The one concept to understand first

A [Smart Router](https://docs.orq.ai/ai-gateway/smart-router) is a model id.

| Term | Meaning |
|---|---|
| pool | the models the router may pick from |
| `model_ref` | the string you pass as `model`, e.g. `orq-research@orq/ws-refund-router` |
| profile | `COST`, `BALANCED` or `QUALITY`: how strongly it prefers cheaper over stronger models |
| band | Easy, Medium or Hard group of the pool, ranked by intelligence index |

The trace gets a `span.auto_router` span; the `span.chat_completion` below it names the winner.

A routing rule sits in front: its condition decides if it applies, and the target says where the request goes instead. Example condition: `metadata["tier"] == "free" && model == "openai/gpt-6.2-sol"`. A condition can read `model`, `metadata["key"]`, `identity`, `headers["name"]` and `project`. A match replaces the request's `model`, `load_balancer` and `fallbacks`.

```python
router = orq.smart_routers.create(key="ws-refund-router", models=POOL, profile="SMART_ROUTER_PROFILE_COST").smart_router
chat("What is your refund window?", model=router.model_ref)
```

![Diagram: how the gateway decides which model answers. A matching routing rule replaces the model, load balancer and fallbacks of the request and leaves a span.load_balancer span; otherwise a Smart Router reference lets the router pick a pool model by profile and leaves a span.auto_router span; otherwise the requested model is used. In every case span.chat_completion names the winner.](assets/routing-decision.png)

## Steps

Open [`modules/smart-routing/run.py`](https://github.com/orq-ai/orq-workshop/blob/main/modules/smart-routing/run.py). Fill the `TODO`s; the solution is on the [`solution` branch](https://github.com/orq-ai/orq-workshop/blob/solution/modules/smart-routing/run.py).

The sample output below is from an earlier run on the 5.x pool; ids and costs differ in your run.

### Step 1 · Create the router and watch it pick

Pick 3 or 4 enabled models: `orq models list -o json | jq -r '.[] | select(.enabled) | .provider + "/" + .model_id'`. Create with profile `COST`, then send one easy and one hard prompt to the `model_ref`.

The router key must be lowercase (`^[a-z0-9-]+$`), so `WS_PREFIX` must be lowercase. If `ws-refund-router` already exists, it keeps its profile (`QUALITY` in the shared workspace); `COST` applies only when your script creates it.

```bash
$ uv run python modules/smart-routing/run.py
```

Expected output:

```text
── Step 1 · Create the router and watch it pick ───────
router   : orq-research@orq/ws-refund-router
profile  : SMART_ROUTER_PROFILE_COST
pool     : openai/gpt-5.6-luna, openai/gpt-5.4-nano, openai/gpt-5.6-terra, openai/gpt-5.6-sol, anthropic/claude-haiku-4-5-20251001
easy     : gpt-5.4-nano                 $0.000252  auto_router=True  trace=652980825beda63f63a3b75d0d070451
hard     : gpt-5.6-sol                  $0.010120  auto_router=True  trace=1b36291f76704d1b3137a7ac4868f610
next     : open the hard trace; the span.auto_router span carries the band the request landed in
```

The model is read from the trace, not from the response: `orq.traces.list_spans(trace_id=...)` returns `span.auto_router` followed by `span.responses` with the chosen model. Open the hard trace in the Studio: the `span.auto_router` span carries the band the request landed in.

### Step 2 · Switch the profile

`orq.smart_routers.update(smart_router_id=..., profile="SMART_ROUTER_PROFILE_QUALITY")`, then repeat the two prompts. The key and `model_ref` do not change, so the app does not either.

```text
── Step 2 · Switch the profile ────────────────────────
router   : orq-research@orq/ws-refund-router (same model_ref, the app did not change)
profile  : SMART_ROUTER_PROFILE_QUALITY
easy     : gpt-5.4-nano                 $0.000262  auto_router=True  trace=61cc10fb68261425c601082f1c4323e6
hard     : gpt-5.6-sol                  $0.009380  auto_router=True  trace=af4b1f3ee88d3b8462622e7d1c3bbe4d
next     : compare with step 1; the pick moves only when two pool models are close in band
```

Nothing moved. The prompt picks the band, not the profile, and a band with one model offers no choice. Read the model in the trace, not the bill: cost differences between runs are answer length.

#### The bands

![Studio: the Edit Smart Router panel for ws-refund-router. The mode is set to Quality out of Cost, Balanced and Quality. The model pool is grouped into three bands: Hard holds gpt-5.6-sol at intelligence 53.6 and $8.00, Medium holds gpt-5.6-terra at 45.6 and $4.50 and gpt-5.6-luna at 38.1 and $0.45, and Easy holds gpt-5.4-nano at 30.2 and $0.46 and claude-haiku-4-5-20251001 at 23.7 and $2.00.](assets/studio-smart-router-bands.png)

Each model has an intelligence index (from [Artificial Analysis](https://artificialanalysis.ai)) and a price per million tokens. The platform sorts the pool by index and cuts it into three bands (screenshot: the 5.x pool).

| Mode | Favors | Reach for it when |
|---|---|---|
| **Cost** | cheaper models, escalating only what needs it | routine workload, the bill is the target |
| **Balanced** | neither end | you are measuring before you tune |
| **Quality** | stronger models, whenever the task justifies it | wrong answers cost more than tokens (a refund desk) |

- The prompt is scored first, then the band is picked. The mode only tunes how strongly cheaper models are preferred.
- Index and price are independent: in the screenshot `gpt-5.6-luna` (Medium, $0.45) beats `claude-haiku-4-5` (Easy, $2.00). Rankings by price are wrong and change every few weeks.
- A band with one model is not a routing decision. Put two models in a band to give the profile something to choose.
- If routing is unavailable, the request falls back to the strongest pool model: a Smart Router fails expensive, not closed.

### Step 3 · Pin traffic with a routing rule (trainer demo)

!!! instructor "Instructor demo: a rule applies to the whole shared workspace"
    One participant's rule would reroute everyone's traffic. Participants watch; Steps 1 and 2 do not depend on it.

Steps 1 and 2 let the platform pick the model. A routing rule overrides that pick.

| Use | When | Example |
|---|---|---|
| **Smart router** | the trade-off varies per request and you do not care which model wins | cheap questions cheap, hard ones well |
| **Routing rule** | a policy you must guarantee | free tier never runs on the expensive model; EU tenants stay on EU providers; one model is down |
| **Both** | the rule matches first, then the router (or requested model) picks | a rule pins the free tier to luna; everyone else goes through `ws-refund-router` |

The trainer:

1. Creates `ws-route-sol-to-luna`, scoped to the project, with condition `metadata["tier"] == "free" && model == "openai/gpt-6.2-sol"` and target `openai/gpt-6-luna`.
2. Calls with `model="openai/gpt-6.2-sol"` and `extra_body={"metadata": {"tier": "free"}}`.
3. Opens the trace: a `span.load_balancer` span records the rule's target, and `gpt-6-luna` answers.
4. Deletes the rule.

```python
admin.routing_rules.create(display_name="ws-route-sol-to-luna", project_id=PROJECT_ID, enabled=True,
    expression={"cel": 'metadata["tier"] == "free" && model == "openai/gpt-6.2-sol"'},
    models_config={"mode": "weighted", "models": [{"model": "openai/gpt-6-luna", "weight": 1.0}]}, priority=50)
```

Sample from an earlier run; ids differ:

```console
$ orq request GET /v3/traces/052a64b6c580dc0e17c859d1f50db608/spans -o json | jq -c '.body.data[] | {type, name, model}'
{"type":"span.load_balancer","name":"load-balancer","model":""}
{"type":"trace","name":"responses.openai","model":"gpt-5.4-nano"}
{"type":"span.responses","name":"chat openai/gpt-5.4-nano","model":"gpt-5.4-nano"}
```

A project-scoped rule only matches requests that carry a project scope, and plain router calls do not. The solution therefore uses a workspace-wide rule gated on a metadata key nobody else sends (`metadata["ws_module"] == "03"`) and deletes it in a `finally`.

## Proof

![Studio: Smart Router list showing ws-refund-router (Quality profile) alongside the workspace's other routers.](assets/studio-smart-router.png)

## With your coding agent

```bash
$ orq launch claude
```

Paste `agent_prompt.md`:

<blockquote class="agent-prompt-frame" markdown>
Create a smart router called `ws-refund-router` with the orq.ai MCP tools or the `orq smart-routers` CLI over `openai/gpt-6-luna`, `openai/gpt-6.1-terra`, `openai/gpt-6.2-sol` and `openai/gpt-6.2-astra` with the COST profile. Send 5 refund questions of mixed difficulty to its `model_ref`, then use `query_analytics` to compare the cost of those 5 calls against 5 identical calls sent straight to `openai/gpt-6.2-sol`. Report cost per call, which model the router picked for each, and whether COST or QUALITY is the right profile for a refund desk.
</blockquote>

## Done when

- [ ] `orq smart-routers list` shows `ws-refund-router` with your pool
- [ ] Two traces with a `span.auto_router` span name different models for the easy and the hard prompt
- [ ] Trainer demo: one trace with a `span.load_balancer` span shows `gpt-6-luna` answering a request that asked for `gpt-6.2-sol`

## Gotchas

- A Smart Router referenced by an experiment cannot be deleted. Update its pool or profile, or create a new key.
- Condition syntax: `metadata["tier"]` works, `metadata.tier` is rejected; `identity` is a string, not `identity.id`; headers are `headers["x-tier"]`.
- Workspace-wide rules apply to everyone: gate the condition on a metadata key you own and delete the rule when done.
- New rules and updates take a few seconds to reach the gateway; the solution waits 10 s.
- A matching rule replaces `model`, `load_balancer` and `fallbacks`; it does not merge.
- `anthropic/claude-haiku-4-5` shows `enabled: false` while the dated id `anthropic/claude-haiku-4-5-20251001` is enabled. Test a model with `orq chat create` before putting it in a pool.

More: [Known issues](https://orq-ai.github.io/orq-workshop/reference/known-issues/).

## Go further

**The same from the CLI.** Use your own key; the shared `ws-refund-router` already exists.

```bash
$ orq smart-routers list -o json | jq -c '.data[] | select(.key=="ws-refund-router") | {key, model_ref, profile, models}'
$ orq smart-routers create \
    --key ${WS_PREFIX}cli-router \
    --models openai/gpt-6-luna --models openai/gpt-6.1-terra \
    --models openai/gpt-6.2-sol --models openai/gpt-6.2-astra \
    --body-profile SMART_ROUTER_PROFILE_COST
```

- `--models` repeats once per model (2 to 50, distinct, enabled in the workspace).
- The profile flag is `--body-profile`; `--profile` is the CLI's auth profile.
- `--key` must be unique in the workspace; it becomes the `model_ref`.
- `orq smart-routers create --example` prints the raw body.

**Combine both.** Put the router's `model_ref` in a routing rule's `models_config` so a whole tier is auto-routed, and keep `fallbacks` (from this morning's gateway session) on the request for provider outages.

**Session affinity** (release [4.17](https://docs.orq.ai/changelog/release-4-17)) keeps every turn of a conversation on the model picked for its first turn, so the provider prompt cache survives. A harder later turn can still move up, never down. Turn it on per router, pin for 1 to 60 minutes.


## End state

A Smart Router `ws-refund-router` and traces that show which model it picked and why, in your workspace under the `ws-` prefix (`make reset-workspace` removes them). The routing rule from the demo is deleted. Next: [Evaluators and experiments](https://orq-ai.github.io/orq-workshop/modules/evaluators-and-experiments/).

## Official docs

- [Smart Router](https://docs.orq.ai/ai-gateway/smart-router)
- [Routing rules](https://docs.orq.ai/ai-gateway/configuration/routing-rules)
- [Span attributes](https://docs.orq.ai/ai-studio/observability/span-attributes)
