# December 9th Session

The day runs 09:00 to 17:30. In the morning the trainer shows each component of orq.ai in the Studio, and before lunch you try them yourself in the Studio. After lunch you set up the CLI and use the same components from the CLI, the MCP server and your coding agent. Each linked module has its steps, and the module's `Done when` list tells you when you're finished.

Before the afternoon: get your API key and seat prefix from the onboarding site, then clone this repo.

Coding agent: the training workspace pays for OpenAI models only. Pick one:

- Claude Code on your own Claude subscription. orq.ai traces the calls, and your subscription pays for them:

    ```bash
    orq launch claude --subscription -- -p "Reply with the single word ok"
    ```

- [OpenCode](https://opencode.ai) or [Codex](https://github.com/openai/codex) on an OpenAI model, billed to the workspace:

    ```bash
    orq launch opencode --model openai/gpt-6-luna -- run "Reply with the single word ok"
    ```

<!-- run-of-show -->
