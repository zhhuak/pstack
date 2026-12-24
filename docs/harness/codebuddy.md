# pstack in CodeBuddy Code

pstack skills use Cursor names. This reference covers CodeBuddy Code (the `codebuddy` CLI and CodeBuddy IDE sessions running on CodeBuddy Code). Read this file once per session, then map each Cursor name in a skill with the tables below. `<pstack>` means the folder that holds `skills/` and `docs/` (for an installed plugin, the versioned cache folder). If a Cursor field has no row, drop it and say so. Never pass a field or value the tool schema rejects.

Install pstack as a plugin or as standalone skills:

- Plugin install. In CodeBuddy, run `/plugin marketplace add zhhuak/pstack`, then `/plugin install pstack@pstack` (or from a shell: `codebuddy plugin marketplace add zhhuak/pstack` and `codebuddy plugin install pstack@pstack`), then `/reload-plugins` or start a new session. For local development, run `codebuddy --plugin-dir /path/to/pstack`, or `/plugin marketplace add /path/to/pstack` followed by `/plugin install pstack@pstack`. CodeBuddy reads `.codebuddy-plugin/plugin.json` (also `.workbuddy-plugin/` and `.claude-plugin/`), not root `plugin.json` or `.cursor-plugin/plugin.json`. To update after a version bump, run `codebuddy plugin marketplace update pstack` then `codebuddy plugin update pstack@pstack` (pass `pstack@pstack`, not bare `pstack`, which fails to resolve the marketplace). Installed plugins run from `~/.codebuddy/plugins/cache/pstack/pstack/<version>/`, which contains `skills/`, `agents/`, and `docs/`. Type plugin skills as `/pstack:<name>` (or `/<name>` when no other skill shares the name).
- Standalone skill install. Copy the skill folders you want from `skills/` into `.codebuddy/skills/` (project) or `~/.codebuddy/skills/` (user). Type standalone skills as `/<name>`. CodeBuddy supports `disable-model-invocation: true` natively: those skills stay out of the model's Skill tool and run only when typed or read directly.

## Tools

| Cursor | CodeBuddy |
| --- | --- |
| `Task` | `Agent` with `description`, `prompt`, `subagent_type`, and optional `model`, `run_in_background`, `resume`, `max_turns`. The `Agent` tool has no `effort` parameter. |
| `AskQuestion` | `AskUserQuestion` when the session offers it. Otherwise ask in plain text with numbered options. |
| Open a todolist, or copy steps into the todolist tool | Use `TodoWrite` if the session offers it. Otherwise keep the list in your reply and update it at each phase. |
| Run another pstack skill (`/name` or "the **name** skill") | `Read` `<pstack>/skills/<name>/SKILL.md` and follow it. Most pstack skills set `disable-model-invocation: true`, so they do not appear in the Skill tool's catalog. When you ask the user to type it, write `/pstack:<name>` for a plugin install or `/<name>` for a standalone install. |
| `Grep`, `Glob` | Built-in `Grep` / `Glob` when offered, or `Bash` with `rg`. |
| `/loop` | Use a watcher subagent for an external event (CI, a merge, a ref moving) and a timed shell command for the heartbeat. Do not assume a built-in `/loop`. |
| `control-ui` | Drive web or Electron with Playwright or a CDP browser and screenshots. |
| `control-cli` | Use `Bash`; drive interactive TUIs with tmux or a PTY. |
| `create-skill` | Follow the Agent Skills format at agentskills.io, or use `skill-creator` when the session provides it. |

## Subagent fields

| Cursor | CodeBuddy |
| --- | --- |
| `subagent_type: generalPurpose` | `subagent_type: "general-purpose"`. |
| `poteto-agent` | Spawn the plugin's `poteto-agent` agent (`subagent_type: "poteto-agent"` when offered; check `/agents`). CodeBuddy ignores its frontmatter `is_background`, so pass `run_in_background: true` when you want a background worker. Always start `prompt` with `Read <pstack>/skills/poteto-mode/worker.md before anything else.` and give the absolute path of `<pstack>/skills/poteto-mode/SKILL.md` in the brief. When given no path, the agent file's fallback search checks only the current harness's plugin root (`~/.codebuddy/plugins/cache/` in CodeBuddy, `~/.cursor/plugins/` in Cursor, `~/.claude/plugins/` in Claude Code) and stops if no match is found there. If multiple matches exist, it reads that harness's manifest (`.codebuddy-plugin/plugin.json` in CodeBuddy, `.cursor-plugin/plugin.json` in Cursor, `.claude-plugin/plugin.json` in Claude Code) and picks the highest `version` by semantic-version comparison. If the plugin agent is not registered or its name is not accepted, spawn `subagent_type: "general-purpose"` with the same instructions and read `<pstack>/agents/poteto-agent.md` as the role. |
| `comment-sicko` | Spawn the plugin's `comment-sicko` agent if listed, otherwise `general-purpose`. Pass the contents of `<pstack>/skills/no-comments/references/comment-sicko.md` (or tell it to read that file first), then the scope. |
| `readonly: true` | `subagent_type: "Explore"`. CodeBuddy's Explore agent is read-only. Also write "do not edit files" in the brief and check `git status` afterward. Explore defaults to the `lite` model variant; pass `model: "inherit"` when it must run on the parent model. |
| `readonly: false` | `subagent_type: "general-purpose"`. It keeps write tools, shell access, and MCP servers. |
| `environment: "cloud"` | Run locally in its own worktree: create one with `git worktree add` and name its path and branch in the brief. |
| `environment: "local"` | Omit. |
| `cloud_base_branch: <b>` | Tell the subagent to check out `<b>` first. |
| `run_in_background: true` | Pass `run_in_background: true` on the `Agent` call in an interactive session. Read the result with `TaskOutput` or on completion notification; do not poll in a loop. In `codebuddy -p` (single-shot print mode) CodeBuddy ignores background mode and runs the subagent synchronously. |
| `resume` | Pass `resume: <agentId>` on a fresh `Agent` call only in the strict resume cases poteto-mode allows. |
| `file_attachments` | List the file paths in `prompt`. |

Limits that shape `swarm`, `arena`, `interrogate`, and worker fan-outs:

- **Subagents do not nest by default.** A CodeBuddy subagent holds no `Agent` tool unless its agent definition sets `tools: Agent`. `poteto-agent` does not set it, and the `Agent` tool has no `tools` parameter. Nesting is also capped at 5 levels below the main session. So a worker asked to run a skill that spawns subagents (`how`, `why`, `arena`, `interrogate`) must do that exploration or review itself inside its own context. Say that nested delegation is unavailable in CodeBuddy rather than failing a spawn.
- **Concurrency and session spawn budget.** Concurrent subagents default to 20 (`CODEBUDDY_CODE_MAX_CONCURRENT_SUBAGENTS`), and `Agent` tool spawns share a per-session budget of 200 (`CODEBUDDY_CODE_MAX_SUBAGENTS_PER_SESSION`). Size large fan-outs below the cap and state how many workers actually ran.
- **Plugin agent frontmatter.** CodeBuddy reads `name`, `description`, `model`, `effort`, `tools`, `disallowedTools`, `background`, `isolation: "worktree"`, `maxTurns`, `skills`, and `memory` from `agents/*.md`. It ignores `is_background`, and it ignores `permissionMode`, `hooks`, and `mcpServers` on plugin agents.

## Models

`model` on the `Agent` tool accepts a CodeBuddy model ID or alias, or the routing values `"inherit"`, `"default"`, `"lite"`, and `"reasoning"`. Never pass a Cursor slug (`claude-opus-5-5-xhigh-fast`) or an effort token to it.

| Cursor | CodeBuddy |
| --- | --- |
| `claude-<family>-<version>-<effort>[-fast]`, or another Cursor slug | The CodeBuddy model ID of the same family in the user's `/model` model list, passed alone as `model`. Drop `-fast` and the effort token. If no model of that family is available in CodeBuddy, use `model: "inherit"` and say so. |
| `auto` or `inherit-parent` | `model: "inherit"`, which runs on the parent session model instead of a subagent's default model. |
| The `pstack-models.mdc` rule, `~/.cursor/rules/pstack-models.mdc` | `~/.codebuddy/rules/pstack-models.md` (with `alwaysApply: true` frontmatter). CodeBuddy loads it into new conversations; also read it at task start in the current session if it exists. Values are CodeBuddy model IDs or `inherit-parent` (map to `model: "inherit"` on spawn), never `<model> <effort>` pairs. |

Review panels (`arena`, `interrogate`) give vendor diversity only when the chosen CodeBuddy model IDs come from distinct vendors in the user's model list. Otherwise state that the panel runs on a single model. `lite` and `reasoning` are routing variants, not proof of distinct vendors.

## setup-pstack

`setup-pstack` writes per-role models. Follow it with these changes:

- Settings file. Write `~/.codebuddy/rules/pstack-models.md`, not `~/.agents/pstack-models.md`.
- Detect. Enumerate model IDs from CodeBuddy's model list (`/model` in chat, or the user's configured model list) plus the routing values `inherit`, `lite`, and `reasoning`. `Agent` accepts `model` only, so pair every model with no effort. Never write a Cursor slug or a model ID you did not confirm.
- Defaults and budget. Map each default slug to a detected CodeBuddy model ID of the same family, or to `inherit-parent` when that family is unavailable. Because values here carry no effort token, step 3's budget leaves each model unchanged; still record the chosen label and effort in the `# budget` line and say that effort changes only via model frontmatter or the session's effort setting.
- Write. Include frontmatter with `description: pstack per-role model choices (overrides skill defaults)` and `alwaysApply: true`, then the comment lines, a comment line `# A value is a CodeBuddy model ID for the Agent tool's model parameter (no effort token). Map inherit-parent to model: "inherit".`, the `# defaults: 3` line, the `# budget` line, and one line per role. Overwrite the whole file. Never write role lines into `CODEBUDDY.md` or `AGENTS.md`.
- Confirm. CodeBuddy loads rules at the start of a new conversation, so tell the user to start a new conversation for the file to take effect.

## Paths

| Cursor | CodeBuddy |
| --- | --- |
| `.cursor/skills/`, `~/.cursor/skills/` | `.codebuddy/skills/`, `~/.codebuddy/skills/` |
| `~/.cursor/plugins/`, `.cursor-plugin/plugin.json` | `~/.codebuddy/plugins/` (installed plugin cache: `~/.codebuddy/plugins/cache/<marketplace>/<plugin>/<version>/`), `.codebuddy-plugin/plugin.json` |
| `.cursor/rules/*.mdc`, always-applied rules | `.codebuddy/rules/*.md` (also `.mdc`) with `alwaysApply: true`, or `CODEBUDDY.md` in the project root (`AGENTS.md` when no `CODEBUDDY.md` exists). CodeBuddy does not read `.cursor/rules`. |
| Custom subagents (`agents/*.md`) | `.codebuddy/agents/<name>.md` (project) and `~/.codebuddy/agents/<name>.md` (user), or `<pstack>/agents/<name>.md` for plugin agents. |
| `https://github.com/cursor/plugins/blob/main/pstack/<path>` | `<pstack>/<path>` when that file exists. Read the local copy and never fetch it. Give the user the URL when they need a link. |
| Transcripts in `~/.cursor/projects/<slug>/agent-transcripts/` | `~/.codebuddy/projects/<slug>/<session-id>.jsonl`. `<slug>` is the workspace path with the leading `/` dropped and each remaining `/` turned into `-` (`/Users/you/proj` becomes `Users-you-proj`; `.` and `_` stay as-is). Subagent transcripts live under `<session-id>/subagents/agent-*.jsonl`. Read only this workspace's folder. |

## Cursor-only features

CodeBuddy has no Cursor Automations, Bugbot, Cursor cloud agents, or built-in PR tool. When a step needs one, put one line in your reply, `Skipped in CodeBuddy: <step>. <reason>.`, then go on to the next step. Do not stop, ask, or retry. When a later step needs what the skipped step made, such as a URL or a key, leave a placeholder and name it in the line.

| Cursor | CodeBuddy |
| --- | --- |
| Cursor Automations: routines, `update_state` routine calls, `api2.cursor.sh/automations` webhooks, routine wakes, and `SendToUser` secret requests | Skip with the line. CodeBuddy scheduled tasks, where present, are not Cursor routines. |
| Bugbot | Bugbot comments on a GitHub PR are ordinary review threads, so triage them with `gh`. Skip a step that starts, waits for, or configures Bugbot when the PR has no Bugbot check or comment. |
| Cursor cloud agents | `environment: "cloud"` maps to a local worktree as in Subagent fields. Skip a step that needs the cloud agent dashboard or its own remote machine. |
| A built-in PR tool | Use `gh` (or the forge command the step gives). That is not a skip, so write no line. |
