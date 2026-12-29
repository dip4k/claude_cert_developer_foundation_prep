# 💻 Deep-Dive Scenario: Claude Code, SDLC Config & Team Extensions (`CCDV-F v1.1`)

> 🔗 **Cross-Domain Synthesis:** Covers **Domain 2 (`D2.3`: Configuration & Software Development Lifecycle (`SDLC`))** and **Domain 3 (`D3.1`–`D3.2`: Claude Code Operation & Customization)**—pairing `CLAUDE.md` / `settings.json` precedence with Rules, Skills, Plugins, Hooks, and headless Continuous Integration (`CI`) examples.

---

## 1. The Big Picture (In Plain English)

Teams using Claude Code across developer laptops and `CI` pipelines constantly trip over two practical questions: **which configuration file wins when settings conflict**, and **which extension mechanism (`CLAUDE.md`, `.claude/rules/`, `SKILL.md`, Hook, Subagent, or Plugin) fits the job**.

**Everyday Analogy — Company Legal Policy vs. A Sticky Note on Your Monitor:**
Enterprise Managed Policy (`settings.json`) is the company's legal compliance lock—no developer's local repository configuration can override it. A `.claude/rules/*.md` file with `paths:` frontmatter is a lab-door sign that only applies inside a specific directory (`src/payments/**`), whereas a `SKILL.md` is a laminated recipe card you pull out only when running a specific workflow.

- **Domains Tested (`CCDV-F v1.1`):**
  - **Domain 2 (`20%`):** `D2.3` (`SDLC` configuration: `CLAUDE.md`, `settings.json`, model pinning, prompt versioning, `CI`)
  - **Domain 3 (`8%`):** `D3.1` (Precedence, permission modes, `--allowedTools` vs. `--tools`, `/compact` vs. `/clear`, headless `-p`), `D3.2` (Skill, Plugin, Rules, Hook, Subagent, Slash Command)

### Top 3 `CCDV-F v1.1` Mistakes to Watch Out For
1. **Putting security blocks in `CLAUDE.md` instead of `settings.json` or Hooks:** `CLAUDE.md` provides probabilistic prompt guidance that the model can occasionally overlook. In contrast, **Enterprise Managed `settings.json`** (where `deny` overrides `ask`, which overrides `allow`) and **`PreToolUse` hooks returning exit code `2`** provide deterministic enforcement that blocks forbidden actions every time.
2. **Confusing `--allowedTools` with `--tools` in headless `CI`:** The `--allowedTools` flag only pre-approves matching tools so they run without prompting. The `--tools` flag restricts the **entire set of built-in tools** exposed to the session.
3. **Loading huge playbooks into root `CLAUDE.md`:** Keeping every workflow and directory rule in the root `CLAUDE.md` wastes context on unrelated tasks. Move path-specific standards into `.claude/rules/*.md` files with `paths:` frontmatter, and move on-demand workflows into `SKILL.md` files (using `context: fork` when isolation is needed).

---

## 2. Core Terminology & Study-Guide Anchor

- **Authoritative References:** Read the [D3 Claude Code Study Guide](../Domain-Study-Guides/D3-Claude-Code.md) for the complete `settings.json` precedence hierarchy, hook exit codes, and session commands (`-c`, `-r`, `--fork-session`, and `-w`). Read the [D2 Applications & Integration Guide](../Domain-Study-Guides/D2-Applications-and-Integration.md) for `SDLC` model pinning (`D2.3`). Review [Quick-Reference.md](../Cheat-Sheets/Quick-Reference.md) for exam-day command flags.
- **Additional Drills:** Practice single-domain scenarios in [`Scenarios.md`](./Scenarios.md) alongside the cross-domain synthesis below.

---

## 3. How the System Works (Extension & `CI` Selection Flow)

```mermaid
---
config:
  fontFamily: "Arial, sans-serif"
  flowchart:
    padding: 16
---
flowchart TD
    Need["Team Workflow Need"] --> Q1{"Must block or run\ndeterministically?"}
    Q1 -->|"Yes (Hard Gate)"| Gate["PreToolUse Hook (exit 2)\nor Managed settings.json"]
    Q1 -->|"No (Guidance/Recipe)"| Q2{"Applies only to\ncertain file globs?"}
    Q2 -->|"Yes"| Rules[".claude/rules/*.md\n(paths: frontmatter)"]
    Q2 -->|"No"| Q3{"On-demand playbook\nfor a repeatable task?"}
    Q3 -->|"Yes"| Skill["SKILL.md\n(context: fork if noisy)"]
    Q3 -->|"No (Always-on)"| Claude["CLAUDE.md\n(Keep concise)"]
    Skill --> Share{"Share across\n10+ repos/squads?"}
    Share -->|"Yes"| Plugin["Versioned Plugin\n(.claude-plugin/\nplugin.json)"]
    Share -->|"No"| LocalSkill["Keep in .claude/skills/\n(Single Repo)"]
```

1. **Hard security or compliance gate:** Enforce non-negotiable blocks using **Enterprise Managed `settings.json`** (`deny` rules) or a **`PreToolUse` hook** that returns exit code `2`. This works because Claude Code evaluates managed policy rules and hook exit codes deterministically outside the model's reasoning loop, so the action cannot slip through regardless of how the prompt is phrased. If you instead write "never edit `.env`" inside `CLAUDE.md`, the model treats it as probabilistic guidance and may still violate the rule during a complex debugging session.
2. **Directory- or file-type-specific rules:** Place conventions that apply only to part of a repository inside **`.claude/rules/*.md`** with `paths:` frontmatter. This keeps your root `CLAUDE.md` small because Claude Code loads each rule file only when the session touches files matching its declared glob pattern. If you dump every folder's conventions into root `CLAUDE.md`, you burn context budget on unrelated tasks and dilute the instructions that actually matter for the current file.
3. **On-demand workflow or team-wide bundle:** Store repeatable, task-specific playbooks in a **`SKILL.md`** file, and set `context: fork` when a noisy multi-step workflow (such as a pull-request review) should run in an isolated context. When the same Skills, Hooks, and slash commands need to be shared across many repositories or engineering squads with versioned upgrades, package them into a **Plugin** (`.claude-plugin/plugin.json`). Trying to distribute a multi-team workflow by copy-pasting Markdown into every repository's `CLAUDE.md` or into a gitignored `.claude/settings.local.json` file breaks versioned updates and drops executable hooks.

---

## 4. Usage Flow 1: Deterministic `PreToolUse` Gate + Scoped Rules (`D3.2`)

**Scenario Delta:** A payments team pairs a path-scoped rule (`.claude/rules/api-handlers.md` with `paths: ["src/api/**/*.py"]`) and an isolated `pr-review` Skill (`context: fork`) with a deterministic Python `PreToolUse` hook that blocks `.env` edits via exit code `2`.

```python
import json
import sys


def main() -> None:
    """Block edits to .env files deterministically via PreToolUse exit code 2."""
    payload = json.load(sys.stdin)
    file_path = str(payload.get("tool_input", {}).get("file_path", ""))

    if file_path.endswith(".env") or "/.env." in file_path:
        # Exit code 2 blocks the tool call and sends stderr back to Claude.
        print("Blocked: Editing .env files is forbidden by policy.", file=sys.stderr)
        sys.exit(2)

    sys.exit(0)


if __name__ == "__main__":
    main()
```

**Step-by-step code walkthrough:**
- **`payload = json.load(sys.stdin)`:** Reads the structured hook event passed by Claude Code over standard input. Parsing the JSON payload rather than guessing from text ensures your policy inspects the exact tool call Claude is about to run.
- **`file_path = str(payload.get("tool_input", {}).get("file_path", ""))`:** Safely extracts the target path from the tool input dictionary and defaults to an empty string when absent. This prevents the hook from crashing with a `KeyError` when called for tool inputs that do not carry a `file_path` field.
- **`if file_path.endswith(".env") or "/.env." in file_path:`:** Matches both bare `.env` files and environment-specific variants such as `/.env.production`. Without the second check, a policy guard would silently miss variant secret files.
- **`print(..., file=sys.stderr)` followed by `sys.exit(2)`:** Writes a clear explanation to standard error and exits with code `2`, which tells Claude Code to block the tool call deterministically and feed the error message back to Claude. Returning exit code `0` or putting the same rule in `CLAUDE.md` would fail to enforce a hard security gate.
- **`sys.exit(0)`:** Explicitly approves non-matching tool calls so normal editing continues without interruption.

See the [D3 Claude Code Study Guide](../Domain-Study-Guides/D3-Claude-Code.md) for full `.claude/rules/*.md` and `SKILL.md` frontmatter templates.

---

## 5. Usage Flow 2: Headless `CI` Audits & Model Pinning (`D2.3`, `D3.1`)

**Scenario Delta:** An automated pull-request security audit pins an explicit model snapshot, restricts the available toolset to read-only tools, disables interactive prompts, and enforces a JavaScript Object Notation (`JSON`) schema. Your `CI` script must always verify that `"is_error"` is `false`, `"subtype"` is `"success"`, **and** `"permission_denials"` is an empty array in the `JSON` output before passing the job, because `claude -p` exits with code **`0`** even when tools are denied. On untrusted pull-request checkouts, also pass **`--bare`** or **`--setting-sources user`** so repository `hooks` and `.mcp.json` files do not execute automatically.

```bash
claude -p "Review the git diff for authentication regressions" \
  --bare \
  --model claude-sonnet-5-5 \
  --tools "Read,Grep,Glob" \
  --allowedTools "Read,Grep,Glob" \
  --permission-mode dontAsk \
  --output-format json \
  --json-schema '{"type":"object","properties":{"issues":{"type":"array"}},"required":["issues"]}'
```

**Step-by-step code walkthrough:**
- **`claude -p "..."`:** Runs Claude Code in non-interactive print mode for automated pipelines. Remember that `-p` alone does not fail the process with a non-zero exit code when a tool is denied, so downstream `CI` logic must still inspect the JSON output.
- **`--bare`:** Prevents repository-level hooks and `.mcp.json` files from executing automatically on untrusted pull-request checkouts. Leaving this out allows an attacker-modified repository to run arbitrary hook commands inside your `CI` runner.
- **`--model claude-sonnet-5-5`:** Pins an explicit model identifier instead of a floating alias. This prevents silent upstream model updates from changing audit behavior or output structure overnight.
- **`--tools "Read,Grep,Glob"`:** Removes every built-in tool outside the read-only list from the session entirely. Relying on `--allowedTools` alone is a common exam trap because it leaves dangerous tools like `Bash` or `Write` available to the model.
- **`--allowedTools "Read,Grep,Glob"`:** Pre-approves the allowed read-only tools so they execute immediately without requesting interactive confirmation.
- **`--permission-mode dontAsk`:** Ensures the headless `CI` run never hangs waiting for a human to approve an unexpected tool request.
- **`--output-format json` and `--json-schema '...'`:** Forces machine-readable JSON output that conforms to the required `issues` array contract, making it safe for `CI` scripts to parse and validate.

See the [D3 Claude Code Study Guide](../Domain-Study-Guides/D3-Claude-Code.md) for interactive session lifecycle flags (`-c`, `-r`, `--fork-session`, `-w`).

---

## 6. Practice Questions (Try Before Peeking!)

### Q1. Sharing a Multi-Squad Workflow With a Deterministic Policy Gate
Ten engineering squads want to adopt a standardized pull-request review workflow consisting of one `PreToolUse` hook (blocking `.env` edits), two slash commands, and a `SKILL.md` checklist—with versioned upgrades. How should the team package and distribute this?

- **A)** Copy-paste all instructions into every repository's root `CLAUDE.md`.
- **B)** Package the hook, slash commands, and Skill into a versioned **Claude Code Plugin** (`.claude-plugin/plugin.json`).
- **C)** Put the checklist inside `.claude/settings.local.json`.
- **D)** Build a custom `MCPServer` solely to serve static Markdown text.

<details>
<summary>Show Answer & Explanation</summary>

- **Domain & Main Topic:** `D3.2` (Claude Code Customization and Extension)
- **Why Correct (`B`):** Plugins bundle Skills, slash commands, hooks, subagents, and Model Context Protocol (`MCP`) configurations into a single installable package declared by `.claude-plugin/plugin.json`. This gives all ten engineering squads one versioned distribution unit so upgrades roll out consistently and the deterministic `PreToolUse` hook travels with the checklist.
- **Why Other Options Are Incorrect:**
  - **A is wrong:** Copying instructions into every repository's root `CLAUDE.md` looks simple at first, but it bloats context on unrelated tasks and leaves no versioned upgrade path when the workflow changes. Worse, plain Markdown inside `CLAUDE.md` cannot execute or enforce a deterministic `PreToolUse` hook to block `.env` edits.
  - **C is wrong:** Putting the checklist in `.claude/settings.local.json` fails for team rollout because that file is gitignored and reserved strictly for an individual developer's personal overrides. Even if it were shared manually, it does not package slash commands, Skills, and hooks into a versioned bundle.
  - **D is wrong:** Building a custom `MCP` server is tempting when teams want centralized updates, but `MCP` servers are designed for live external input and output (`I/O`) integrations rather than serving static Markdown text. An `MCP` server also does not install local Claude Code hooks or slash commands.
- **When to Pick Which (Exam Hint):** Whenever a scenario asks how to share and version a reusable bundle of Skills, Hooks, and slash commands across multiple teams or repositories, choose a **Claude Code Plugin** (`.claude-plugin/plugin.json`). If the requirement is only a single-repository workflow, keep it in `.claude/skills/` instead.

</details>

---

### Q2. Restricting Tools and Pinning Models in Unattended `CI` Audits
A `CI` pipeline runs `claude -p "..." --allowedTools "Read,Grep"` using a floating model alias, assuming `Bash` and `Write` are removed. During a run, the agent still attempts to call `Bash`, hangs waiting for approval, and changes output formatting after an upstream update. What fixes both issues?

- **A)** Add `--tools "Read,Grep"`, `--permission-mode dontAsk`, and `--model` with a **pinned explicit model ID**.
- **B)** Remove `--allowedTools` and move the tool restriction into `CLAUDE.local.md`.
- **C)** Pass `--fork-session` so `Bash` runs in a separate branch.
- **D)** Set `temperature=0.0` so Claude only calls `Read`.

<details>
<summary>Show Answer & Explanation</summary>

- **Domain & Main Topic:** `D3.1` & `D2.3` (Headless `CI`, Tool Restriction & Model Pinning)
- **Why Correct (`A`):** Each flag solves a distinct failure mode in the scenario. Passing `--tools "Read,Grep"` removes `Bash`, `Write`, and all other built-in tools from the session entirely, passing `--permission-mode dontAsk` stops unattended `CI` from hanging on interactive approval prompts, and passing `--model` with a pinned explicit model identifier prevents silent upstream updates from changing output formatting.
- **Why Other Options Are Incorrect:**
  - **B is wrong:** Moving the restriction into `CLAUDE.local.md` fails for two reasons: the file is gitignored (so `CI` runners typically do not even have it) and it provides only probabilistic prompt guidance rather than a hard toolset restriction. Removing `--allowedTools` without setting `--tools` also leaves `Bash` available to the session.
  - **C is wrong:** Passing `--fork-session` sounds like isolation, but it only branches conversation history into a new session. It does not restrict available tools, prevent approval hangs, or pin the model version.
  - **D is wrong:** Setting `temperature=0.0` is tempting if you want deterministic output, but it is invalid on `4.7+` and `5.x` models. Even where supported on older models, temperature never removes built-in tools like `Bash` or stops `CI` from prompting for approval.
- **When to Pick Which (Exam Hint):** For safe, reproducible headless `CI` runs, look for the option that combines **`--tools`** (to shrink the available toolset), **`--permission-mode dontAsk`** (to prevent interactive hangs), and a **pinned `--model` ID** (to prevent drift). Reject answers that try to enforce tool restrictions through Markdown files or temperature settings.

</details>

---

## 7. Self-Check & Exam-Day Memory Hook

- **Configuration Precedence:** Enterprise Managed Policy overrides Local settings, which in turn override User settings, and `deny` always overrides `allow`. This prevents a developer's repository configuration from weakening an organization-wide security policy.
- **Deterministic Enforcement:** Put hard security and compliance blocks in Enterprise Managed `settings.json` (`deny`) or in a `PreToolUse` hook that exits with code `2`. Never rely on `CLAUDE.md` alone for security gates, because prompt guidance is probabilistic.
- **Scoped Rules:** Store directory- or file-type-specific conventions in `.claude/rules/*.md` with `paths:` frontmatter. This keeps your root `CLAUDE.md` concise and avoids loading irrelevant guidance into every session.
- **Reusable Workflows:** Package task-specific playbooks in `SKILL.md` and use `context: fork` when a noisy review needs an isolated context. This avoids cluttering the main conversation history with intermediate steps.
- **Team Distribution:** Bundle Skills, Hooks, slash commands, subagents, and `MCP` configurations into a versioned Plugin (`.claude-plugin/plugin.json`) when sharing across multiple squads. Avoid copy-pasting Markdown across repositories or storing team config in gitignored `settings.local.json`.
- **Safe Headless `CI`:** Pair `--tools` with `--permission-mode dontAsk`, a pinned explicit `--model` identifier, and `--bare` (or `--setting-sources user`) on untrusted pull-request checkouts. This prevents `Bash` access, interactive hangs, model drift, and automatic execution of untrusted repository hooks or `.mcp.json` files.
- **Verify `CI` Results Explicitly:** Always inspect the JSON response for `"is_error": false`, `"subtype": "success"`, and an empty `"permission_denials"` array before passing a job. Never trust the exit code alone, because `claude -p` exits with code `0` even when tools are denied.
