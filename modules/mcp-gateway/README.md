# MCP gateway

!!! abstract "One set of tools, one allow-list"
    A gateway sits between MCP clients and an upstream MCP server. It decides which tools a client sees. Hidden tools do not exist for that client, and every call, denied ones included, is logged.

## Starting point

Done: [Setup](https://orq-ai.github.io/orq-workshop/modules/setup/), [Tracing](https://orq-ai.github.io/orq-workshop/modules/tracing/).
Command: `make module M=mcp-gateway`. Time: 20 min.
Steps 2-3 run on your `orq auth login` session (a project API key gets 403 there); step 4 uses the gateway with your API key.

## Goal

Trainer demo: watch one gateway `ws-refund-gateway` expose two of three tools of an upstream server, a Python client and a coding agent use it, the hidden tool denied, and a managed agent call an MCP tool.

Names use the default prefix `ws-`; yours is `WS_PREFIX` in `.env`.

## Why

A coding agent that can look up orders can also refund them if both tools share a server. A gateway gives clients one governed URL and an allow-list.

## The one concept to understand first

| Entity | Role |
|---|---|
| MCP Server | The upstream registration (URL, auth, synced tools) |
| MCP Gateway | What clients connect to: one URL, an allow-list per server |
| Managed agent | Attaches to the Server by tool id, not to the Gateway |

![Diagram: the MCP trust chain. An MCP client calls the MCP Gateway with a bearer key; the gateway exposes two of the three tools synced from the MCP Server, which fronts app/mcp_server.py over HTTPS; a managed agent attaches to the MCP Server directly by tool id.](assets/mcp-trust-chain.png)

The upstream URL must be public (loopback and private addresses are rejected). With `MCP_SERVER_URL` empty, the module registers the public DeepWiki server (3 read-only tools, no auth) as upstream. That is the path shown below. Sample outputs are from an earlier run; your ids and costs differ.

## Steps

!!! instructor "Instructor demo"
    The trainer runs the module; participants watch, then add a gateway tool in the Build block, signed in with `orq auth login`.

Step numbers match `run.py`. Step 1 (calling your own local server, `make mcp-server`) is optional and skipped in the demo.

### Step 2 · Register the upstream server in the MCP Portal

```text
── Step 2 · Register the upstream server in the MCP Portal ──
server   : ws-refund-mcp → https://mcp.deepwiki.com/mcp
note     : MCP_SERVER_URL is empty: using the public DeepWiki server as a stand-in for app/mcp_server.py
id       : mcp_server_01M2KA1E0FEMXWTYQ3CEWQZWH0
sync     : SYNC_STATUS_SYNCED tools=3 errors=[]
tool     : ask_question             id=01M2KA1F2H73KQMYRZCH7822KE annotations=None
tool     : read_wiki_contents       id=01M2KA1F2H73KQMYRZCJHFB9T7 annotations=None
tool     : read_wiki_structure      id=01M2KA1F2H73KQMYRZCP99G2RS annotations=None
next     : try one without a gateway: orq mcp-servers test-tool mcp_server_01M2KA1E0FEMXWTYQ3CEWQZWH0 --tool-name <name> --arguments '{...}'
```

`orq.mcp_servers.create(...)` then `orq.mcp_servers.sync(id=)`. Sync discovers the tools and gives each an id.

Try a tool from the CLI without a gateway in between:

```bash
$ orq mcp-servers test-tool <server_id> --tool-name read_wiki_structure --arguments '{"repoName":"modelcontextprotocol/python-sdk"}'
```

### Step 3 · Create the gateway with two exposed tools

```text
── Step 3 · Create the gateway with two exposed tools ──
gateway  : ws-refund-gateway (mcp_gateway_01M2KA1FED3EZRQNCNYKWKPHD9)
mode     : MCP_GATEWAY_MODE_DIRECT exposed=2
url      : https://my.orq.ai/v3/mcp/ws-refund-gateway
exposed  : read_wiki_structure, read_wiki_contents
hidden   : ask_question
tool     : read_wiki_contents                       ← ws-refund-mcp/read_wiki_contents
tool     : read_wiki_structure                      ← ws-refund-mcp/read_wiki_structure
next     : the tool lines come from `orq mcp-gateways list-tools`: exposed name ← server_key/upstream name
```

```python
orq.mcp_gateways.create(
    key="ws-refund-gateway", display_name="Refund gateway (workshop)", mode="MCP_GATEWAY_MODE_DIRECT",
    server_links=[{
        "mcp_server_id": server_id, "alias": "refund", "enabled": True,
        "tool_exposure": {"mode": "MCP_TOOL_EXPOSURE_MODE_SELECTED", "tool_ids": [read_wiki_structure_id, read_wiki_contents_id]},
    }],
)
```

The `tool` lines come from `orq mcp-gateways list-tools <gateway-id> -o json`: exposed name on the left, `server_key/upstream_tool_name` on the right. `ask_question` is not in `tool_ids`, so it does not exist for gateway clients.

### Step 4 · Consume the gateway from Python, then from a coding agent

```text
── Step 4 · Consume the gateway from Python ───────────
url      : https://my.orq.ai/v3/mcp/ws-refund-gateway
server   : 'orq-mcp-gateway' protocol=2024-11-05
tool     : read_wiki_contents               View documentation about a GitHub repository.
tool     : read_wiki_structure              Get a list of documentation topics for a GitHub repository.
server   : 'orq-mcp-gateway' protocol=2024-11-05
call     : read_wiki_structure({"repoName": "modelcontextprotocol/python-sdk"}) → is_error=False
result   : Available pages for modelcontextprotocol/python-sdk:  - 1 Overview   - 1.1 Installation & Dependencies   - 1.2 Key Concepts & Architecture - 2 FastMCP / MCPServer Framework   - 2.1 Creating a FastMCP Server   - 2.2 Tool System   - 2.3 Resources & Prompts   - 2.4 Function Metadata & Schema Generation
server   : 'orq-mcp-gateway' protocol=2024-11-05
denied   : ask_question → MCPError: tool "ask_question" not found
next     : AI Gateway > MCP Portal > MCP Gateway > ws-refund-gateway > Overview shows both calls, the denied one included
```

Same `mcp` client, plus a bearer header. The hidden tool is absent, not forbidden: `tools/list` omits it and `tools/call` answers `not found`.

A coding agent registers the same URL (trainer only: this writes to the Claude config):

```bash
$ claude mcp add --transport http refund https://my.orq.ai/v3/mcp/ws-refund-gateway --header "Authorization: Bearer $ORQ_API_KEY"
$ claude mcp list
```

Open **AI Gateway > MCP Portal > MCP Gateway > ws-refund-gateway > Overview**: calls, errors, P95 latency, and per call the exposed name, upstream name, status and key. The `ask_question` call shows as denied.

### Step 5 · Give the managed agent one MCP tool

```text
── Step 5 · Give the managed agent one MCP tool ───────
agent    : ws-refund-agent-mcp (copy of ws-refund-agent)
mcp tool : {"type": "mcp", "key": "ws-refund-mcp", "tool_id": "01M2KA1F2H73KQMYRZCP99G2RS"}
tools    : function, function, function, retrieve_knowledge_bases, query_knowledge_base, mcp
question : List the documentation topics for the GitHub repo modelcontextprotocol/python-sdk. Use your tools.
response : resp_01M2KMGEDC6WD4QET8ZMS9YTYH cost=0.0008942
mcp_call : server=ws-refund-mcp tool=read_wiki_structure status=completed args={"repoName":"modelcontextprotocol/python-sdk"}
answer   : Available documentation topics for `modelcontextprotocol/python-sdk`:  1. **Overview**    - Installation & Dependencies    - Key Concepts & Architecture  2. **F
trace    : 3c995148e4c0afaccde9510aa3156031
span     : MCP Connect: ws-refund-mcp           type=span.tool status=ok 606.0ms
span     : MCP Discover Tools: ws-refund-mcp    type=span.tool status=ok 151.0ms
span     : chat openai/gpt-5.6-luna             type=span.responses status=ok 1193.0ms
span     : read_wiki_structure                  type=span.tool status=ok 234.0ms
next     : the MCP Connect and Discover Tools spans are the agent reaching the server; the span.tool is the call
```

Agents attach to the MCP **Server**, not the gateway: `settings.tools` takes `{"type": "mcp", "key": "ws-refund-mcp", "tool_id": "<tool id from sync>"}`. The agent runs the tool server-side: the response has an `mcp_call` item, the trace an `MCP Connect` span, an `MCP Discover Tools` span and one `span.tool` per call. The gateway URL is for clients outside the platform. The agent is a copy, `ws-refund-agent-mcp`, so `ws-refund-agent` stays untouched.

### Direct mode and key scoping

- **Direct mode** (used here): each upstream tool is its own MCP tool. **Code mode**: one gateway tool does discovery and execution, so the catalog stays out of the model context. Switch in **Settings** on the gateway.
- An API key can be pinned to gateways with `mcp_access={"allowed_mcp_gateway_ids": [...]}` (needs a Management Key).

### Cleanup

```bash
$ uv run python modules/mcp-gateway/run.py --cleanup
```

Deletes `ws-refund-gateway`, `ws-refund-mcp` and `ws-refund-agent-mcp`. Run it after the demo.

## Proof

![Studio: MCP Portal Gateways, filtered to `ws-`, showing ws-refund-gateway with 2 exposed tools and its public URL.](assets/studio-mcp-gateways.png)

![Studio: MCP Portal Servers tab, filtered to `ws-`, showing the upstream server backing the gateway.](assets/studio-mcp-servers.png)

## With your coding agent

```bash
$ orq launch claude
```

Paste `agent_prompt.md`:

<blockquote class="agent-prompt-frame" markdown>
Connect the `ws-refund-gateway` MCP gateway to this coding-agent session and call `read_wiki_structure` for `modelcontextprotocol/python-sdk`. Then try `ask_question` and tell me why the gateway hides it.
</blockquote>


## Done when

Trainer demo. You can say:

- [ ] The gateway exposed two tools and hid the third; the hidden one is "not found" for the client
- [ ] The denied call is visible in the gateway **Overview**
- [ ] The managed agent attached to the **Server** (not the gateway) and its trace has a `span.tool`
- [ ] Which key and which gateway decide who sees which tool

## Gotchas

- A server link without `"enabled": True` is stored disabled and exposes zero tools. The create call succeeds, `exposed_tools_count` is `0`.
- `tool_exposure.read_only: true` keeps only tools that carry a `readOnlyHint` annotation. DeepWiki's tools have none, so `read_only` alone hides everything. Use `tool_ids`.
- The upstream URL must be public. `ssh -R`, `cloudflared` or `ngrok` in front of a local server work; loopback and RFC 1918 hosts are rejected.
- Agents reference MCP tools by server key plus tool id, not by gateway.

More, including SDK and CLI version notes: [Known issues](https://orq-ai.github.io/orq-workshop/reference/known-issues/).

## End state

Gateway `ws-refund-gateway` exposing two tools, the third denied, and one managed-agent trace with an MCP tool span, in the workspace under the `ws-` prefix (`make reset-workspace` removes them). Next: [Managed agents](https://orq-ai.github.io/orq-workshop/modules/managed-agents/).

## Official docs

- [MCP Servers](https://docs.orq.ai/ai-gateway/mcp-portal/mcp-servers)
- [MCP Gateways](https://docs.orq.ai/ai-gateway/mcp-portal/mcp-gateways)
- [API keys (MCP access)](https://docs.orq.ai/ai-studio/organization/api-keys)
- [MCP cookbook](https://docs.orq.ai/ai-studio/cookbooks/chatbots/insurance-claims-mcp-cookbook)
