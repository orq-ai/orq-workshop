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

<!-- run-of-show -->
