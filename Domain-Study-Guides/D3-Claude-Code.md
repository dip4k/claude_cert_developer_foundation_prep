# 💻 Domain 3: Claude Code (`8%`)

🎯 **Blueprint Target:** ~5 of 60 scored items · 🔑 **Named Skills (`v1.1`):** `Claude Code Operation`, `Claude Code Customization and Extension` · 🗺️ [Coverage Matrix](../Coverage-Matrix.md)

---

## 1. Exam Scope & Objective Coverage Map

Domain 3 accounts for **8% of scored items** (~5 of 60 scored questions on Claude Certified Developer — Foundations (`CCDV-F v1.1`)). It is compact, concrete, and high-yield—expect exact rules on these four areas:
- **⚙️ Config precedence:** Understand how the four persistent scopes and CLI session flags form five runtime layers for `settings.json`, where a `deny` rule always wins.
- **📚 Memory loading:** Know that `CLAUDE.md` files load via directory-walk concatenation from broadest to narrowest scope rather than a hard override.
- **🚦 Permission & CI controls:** Master all six permission modes and the headless Continuous Integration (`CI`) flags that keep automated runs safe and reproducible.
- **🧩 Extension choice:** Choose accurately among a Hook, Skill, Rules file, Subagent, Slash Command, and Plugin based on deterministic enforcement and sharing needs.

| `v1.1` Named Skill | Study Guide Section | Scenario Bank (`Scenarios.md`) | Artifact Diagnostics (`Diagnostics.md`) | Question Bank (`Questions.md`) |
|---|---|---|---|---|
| **1. Claude Code Operation** | [Section 3](#3-core-mental-model-five-surfaces-config-precedence--extension-layers), [Section 4.1](#41-claude-code-operation-memory-hygiene-plan-mode-and-permission-modes), [Section 6](#6-decision-frameworks--constraint-flip-scenarios) | [`S10`](../Scenario-Bank/Scenarios.md#s10--enterprise-policy-vs-developer-override-d31-precedence--permission-modes) | [`AD06`](../Artifact-Diagnostics/Diagnostics.md#ad06--claude-code-ci-job-hangs-waiting-for-approval-d31-d32-d83) | [`Q12`](../Question-Bank/Questions.md#q12--d31), [`Q13`](../Question-Bank/Questions.md#q13--d31) |
| **2. Claude Code Customization and Extension** | [Section 4.2](#42-claude-code-customization-and-extension-hooks-rules-skills-subagents-and-plugins), [Section 5](#5-progressive-worked-examples-cli-json--python-312), [Section 7](#7-failure-modes--troubleshooting) | [`S11`](../Scenario-Bank/Scenarios.md#s11--packaging-team-migration-workflow-d32-extension-mechanism-selection) | [`AD06`](../Artifact-Diagnostics/Diagnostics.md#ad06--claude-code-ci-job-hangs-waiting-for-approval-d31-d32-d83) | [`Q14`](../Question-Bank/Questions.md#q14--d32) |

---

## 2. Prerequisites & Exam Focus

Before studying Domain 3, make sure you are comfortable with Git branches and worktrees, JavaScript Object Notation (`JSON`) and YAML Ain't Markup Language (`YAML`) frontmatter (`SKILL.md`, `.claude/rules/*.md`), and shell exit codes. Because Claude Code runs directly in developer terminals and automated pipelines, small configuration mistakes can either silently stall a `CI` job or leave security guardrails unenforced. On `CCDV-F`, this domain tests **exact operational mechanics**: five-layer `settings.json` precedence where `deny` always wins, all six permission modes (especially `dontAsk` versus `bypassPermissions`), deterministic hook blocking via exit code `2` and `stderr`, headless `-p`, `--bare`, and `--output-format stream-json --verbose` flags, `context: fork` skills, `paths:` rules, and `.mcp.json` versus `~/.claude.json`.

---

## 3. Core Mental Model: Five Surfaces, Config Precedence & Extension Layers

Claude Code is Anthropic's agentic coding harness operating across **five surfaces**: **Command Line Interface (`CLI`)**, **desktop app**, **Integrated Development Environment (`IDE`) extensions** (VS Code and JetBrains), **web**, and **mobile**.

| Surface | Execution Environment & Local Access | Configuration & Model Context Protocol (`MCP`) Behavior | Best-Fit Workflow, Approval UX & Handoff |
|---|---|---|---|
| **`CLI` (`claude`)** | Runs locally in your terminal with full local filesystem, shell, and `Git` worktree access. | Reads all 5 runtime layers (`managed-settings.json` through `~/.claude/settings.json`), `CLAUDE.md`, `.mcp.json` (`stdio` and HTTP), and hooks. | Serves as the primary surface for local engineering, terminal inline prompts, `CI/CD` (`-p --bare --permission-mode dontAsk`), `--worktree` (`-w`) parallel branches, and `--continue` or `--resume`. |
| **Desktop App** | Runs as a local workstation app with visual diff and session management. | Shares local repository `.claude/` rules, `CLAUDE.md`, and local or remote `MCP` servers. | Supports interactive multi-session reviews with native diff-review cards, permission dialogs, and a unified sidebar for parallel worktrees and background tasks. |
| **`IDE` (VS Code / JetBrains)** | Runs embedded inside your editor with live selection, diagnostics, and open-tab context. | Inherits repository `CLAUDE.md`, `.claude/settings.json`, and project `MCP` tools. | Provides inline editor diff hunks, gutter accept or reject controls, `IDE` permission prompts, and handoff or resume with terminal sessions. |
| **Web (`claude.ai/code`)** | Runs in a cloud-hosted sandboxed container cloned from your connected `Git` repository. | Reads committed repository `CLAUDE.md`, `.claude/`, and remote HTTP `MCP` servers; it **does not read `~/.claude/`**, `localhost` `stdio` tools, or gitignored `CLAUDE.local.md` and `settings.local.json`. | Supports asynchronous background tasks on remote branches (independent of your laptop), web UI PR previews, and pulling cloud sessions locally via **`claude --teleport`** (`--resume` does not list cloud sessions). |
| **Mobile (iOS / Android)** | Runs as a companion app connected to your cloud-hosted web sessions. | Shares cloud session state and committed repository context, with no local workstation filesystem or local `stdio` `MCP` access. | Provides push and in-app approval cards to review diffs, monitor progress, or kick off remote background tasks on the go before continuing on `CLI` or `IDE`. |

Because multiple developers, local preferences, and corporate security teams share the same repository, configuration conflicts are inevitable. Claude Code separates **advisory memory** (`CLAUDE.md` and `.claude/rules/*.md`, which **concatenate** additively into context) from **machine-enforced configuration** (`settings.json`, where scalar keys override by precedence while **list keys such as `permissions.allow` merge across files**).

#### A. Advisory Memory (`CLAUDE.md` & `.claude/rules/*.md`) — Concatenates Additively
All matching memory files are loaded and **concatenated** into the context window from broadest to narrowest scope (never overwriting parent instructions):

| Scope | File Path | Merge Behavior & Cloud Parity |
|---|---|---|
| **Enterprise / Managed** | System managed `CLAUDE.md` | Always loaded at the organization level; cannot be removed by repositories. |
| **Project (Shared)** | `./CLAUDE.md` or `./.claude/CLAUDE.md` | Committed to Git; concatenated for all teammates and `claude.ai/code` cloud sessions. |
| **Project (Local)** | `./CLAUDE.local.md` | Gitignored personal repo notes; concatenated on your local machine only. |
| **User (Global)** | `~/.claude/CLAUDE.md` | Personal preferences across all local repos (not read by `claude.ai/code` cloud sessions). |
| **Path-Scoped Rules** | `./.claude/rules/*.md` (`paths:` glob) | Concatenates automatically **only** when Claude reads or edits matching files (such as `**/*.test.ts`). |

#### B. Enforced Settings (`settings.json`) — 5-Layer Precedence & Merging
Unlike `CLAUDE.md`, `settings.json` overrides scalar keys by precedence (`1` beats `2` beats `3`...) while **merging list keys** (`permissions.allow` / `deny` / `ask`) across files, and permission rules evaluate **`deny` first, then `ask`, then `allow`** (first match wins):

| Precedence | Source | Scope & Key Rules |
|---|---|---|
| **1 (Highest)** | **Enterprise Managed Policy** (`managed-settings.json`) | System-managed IT/Security policy; cannot be overridden by CLI flags, repos, or users. |
| **2** | **CLI Flags & Env Vars** | Single-session `--permission-mode`, `--allowedTools`, `--model`, and exported `ANTHROPIC_MODEL` (beats `settings.json` model pins). |
| **3** | **Local Project Overrides** (`.claude/settings.local.json`) | Gitignored per-developer repo overrides (`auto` and `bypassPermissions` are ignored here). |
| **4** | **Shared Project Settings** (`.claude/settings.json`) | Committed team `allow`/`deny` rules, hooks, and plugins (`auto` and `bypassPermissions` are ignored here). |
| **5 (Lowest)** | **User Global Settings** (`~/.claude/settings.json`) | Personal defaults across local repos (not read by `claude.ai/code` cloud sessions). |

```mermaid
---
config:
  fontFamily: "Arial, sans-serif"
  flowchart:
    padding: 16
---
flowchart TD
    CFG["Claude Code Configuration"] -->|"Advisory Guidance (Appends)"| MEM["CLAUDE.md & Rules Concatenation\nManaged + ./CLAUDE.md +\nCLAUDE.local.md + ~/.claude\n+ .claude/rules (paths: globs)"]
    CFG -->|"Enforced Policy (Precedence)"| SET["settings.json Hierarchy\n1. Managed > 2. CLI Flags\n> 3. settings.local.json\n> 4. settings.json > 5. ~/.claude"]
```

### Configuration Files & Paths Inventory

In total, Claude Code uses **four persistent configuration scopes** across **five file families**. Single-session `CLI` flags add a fifth layer for **five runtime layers** on `settings.json`. The five file families are `CLAUDE.md` memory files, `.claude/rules/*.md` modular rules, and `settings.json` / `managed-settings.json` enforced settings. The remaining two families are `MCP` configuration (`.mcp.json` / `~/.claude.json`) and extension directories (`skills/`, `agents/`, `commands/`, and `.claude-plugin/plugin.json`).

- **Enterprise Managed Policy (Organization, System-Managed):**
  - **Managed `CLAUDE.md`:** Located at `/Library/Application Support/ClaudeCode/CLAUDE.md` on macOS, `/etc/claude-code/CLAUDE.md` on Linux or Windows Subsystem for Linux (`WSL`), and `C:\Program Files\ClaudeCode\CLAUDE.md` on Windows, this system-managed file stores organization-wide engineering standards and compliance instructions.
  - **Managed Settings:** Located at `/Library/Application Support/ClaudeCode/managed-settings.json` on macOS, `/etc/claude-code/managed-settings.json` on Linux or `WSL`, and `C:\Program Files\ClaudeCode\managed-settings.json` on Windows (with support for `managed-settings.d/*.json` drop-ins and OS Mobile Device Management (`MDM`) or Registry policies), this system-managed file enforces non-overridable security `deny` rules, allowed `MCP` servers, and organization policies.
- **Project Scope (Repository-Level):**
  - **Local Project Settings (`./.claude/settings.local.json`, gitignored):** Stores your private per-repository permissions, local paths, and experimental hooks.
  - **Local Project Memory (`./CLAUDE.local.md`, gitignored):** Stores your personal per-repository notes, such as local database (`DB`) URLs and personal sandbox workflows.
  - **Shared Project Settings (`./.claude/settings.json`, committed):** Stores team-shared `allow` and `deny` permissions, hooks, and project environment variables.
  - **Shared Project Memory (`./CLAUDE.md` or `./.claude/CLAUDE.md`, committed):** Stores repository-wide build and test commands, architecture invariants, and conventions, alongside subdirectory `CLAUDE.md` files that load on demand.
  - **Project `MCP` Config (`./.mcp.json`, committed):** Defines project-shared `MCP` servers for all developers and `CI` runners.
  - **Modular Rules (`./.claude/rules/*.md`, committed; or `~/.claude/rules/*.md` for personal use):** Stores topic- or path-scoped instructions using `paths:` YAML glob filters.
  - **Skills, Agents, and Commands (`./.claude/{skills,agents,commands}/`, committed; or `~/.claude/{skills,agents,commands}/` for personal use):** Stores reusable workflows (`SKILL.md`), isolated subagents, and `/slash` shortcuts.
  - **Plugin Manifest (`.claude-plugin/plugin.json`, distributed package):** Packages a versioned bundle of skills, hooks, commands, agents, and `.mcp.json` for distribution across multiple repositories.
- **User Scope (All Repositories, Local to User):**
  - **User Global Settings (`~/.claude/settings.json`, or `%USERPROFILE%\.claude\settings.json` on Windows):** Stores personal defaults across all projects, including your preferred model, theme, and personal hooks or permissions.
  - **User Global Memory (`~/.claude/CLAUDE.md`, or `%USERPROFILE%\.claude\CLAUDE.md` on Windows):** Stores personal coding preferences that apply across every repository you open.
  - **User State & Personal `MCP` (`~/.claude.json`, auto-managed directly in your home directory rather than inside `~/.claude/`):** Stores account authentication, trusted folder state, and user- or local-scoped `MCP` servers.

### When to Use What, Why, and Which to Prefer

Knowing all the paths is only half the battle; on the exam and in production, pick the **narrowest, cleanest file** for each job:

1. **Memory & Rules (`CLAUDE.md` vs. `.claude/rules/*.md`):** Put shared repo invariants in `./CLAUDE.md` (or `./.claude/CLAUDE.md` for a minimal root), personal repo notes in gitignored `./CLAUDE.local.md`, cross-repo preferences in `~/.claude/CLAUDE.md`, and path-specific guidelines in `./.claude/rules/*.md` with `paths:` globs so they load only when matching files are touched.
2. **Enforced Settings (`settings.json`):** Commit team `allow`/`deny` rules and mandatory hooks in `./.claude/settings.json`, test personal per-repo overrides in gitignored `./.claude/settings.local.json`, keep personal cross-repo defaults in `~/.claude/settings.json`, and reserve `managed-settings.json` for non-overridable IT/Security guardrails.
3. **`MCP` Config (`.mcp.json` vs. `~/.claude.json`):** Commit `./.mcp.json` for shared project and `CI` `MCP` servers, and use `~/.claude.json` (`claude mcp add --scope user` or `--scope local`) for personal `MCP` servers and CLI authentication or state—never confuse `~/.claude.json` with `~/.claude/settings.json`.
4. **Extensions (Repo vs. User vs. Plugin):** Store repo-specific extensions in `./.claude/{skills,agents,commands,rules}/`, personal cross-repo shortcuts in `~/.claude/...`, and multi-repo toolkits in a versioned Plugin (`.claude-plugin/plugin.json`).

---

## 4. Concepts & Technical Deep Dives

Now that you know where configuration files live and how precedence resolves conflicts, let's examine how Claude Code operates at runtime—from session commands and permission modes to its six customization and extension mechanisms.

### 4.1 Claude Code Operation: Memory Hygiene, Plan Mode, and Permission Modes

```mermaid
---
config:
  fontFamily: "Arial, sans-serif"
  flowchart:
    padding: 16
---
flowchart TD
    LOC["Local CLI / IDE"] -->|"--cloud"| WEB["Web Cloud Session"]
    WEB -->|"--teleport"| LOC
    LOC -->|"remote-control"| REM["Web / Mobile UI\n(Files Stay Local)"]
    LOC -->|"--worktree"| WT["Parallel Git Branch"]
    LOC -->|"-p --bare dontAsk"| CI["Headless CI\n(Check permission_denials)"]
```
Cloud sessions pull locally via `--teleport`, `remote-control` keeps files on your machine, and headless `-p --bare` requires checking `permission_denials`.

#### Memory Hygiene & Session Commands
Because `./CLAUDE.md` is loaded into **every** session's context window, keep it lean: store build/test commands, architecture invariants, and repository conventions rather than 400-line framework tutorials.

- **`/init`:** Bootstraps a starter `./CLAUDE.md` by inspecting the repository's build, test, and lint setup so every session begins with accurate project commands without manual boilerplate. Keep `./CLAUDE.md` lean (**~200 lines max**); remember that **auto memory** stays local on your machine (never reaches cloud sessions), while **server-managed settings** propagate org policy to cloud sessions.
- **`/clear`, `/branch`, `/rewind`, and `/compact [focus]`:** Use `/clear` to wipe conversation history when switching to an **unrelated** task. Use `/branch` (or `--fork-session`) to fork a session so you never corrupt a shared transcript by resuming the same session ID simultaneously in two terminals. Use `/rewind` to step back to an earlier checkpoint, and `/compact [focus]` to summarize older turns in place while keeping what you name (such as `/compact keep the definitions and result ids`).
- **`/status`, `/memory`, `/context`, `/permissions`, `/mcp`, `/config`, `/cost`, `/model`, and `-n`:** Inspects which settings sources loaded (`/status`), opens instruction files (`/memory`), checks remaining context and **Model Context Protocol (`MCP`) tool token usage** (`/context` or `/context all`), inspects **MCP server connections and OAuth sign-in** (`/mcp`), or names sessions (`claude -n <name>`).
- **`--continue` (`-c`), `--resume` (`-r`), `--cloud`, `--teleport`, `/desktop`, and `remote-control`:** Resumes the most recent local session (`--continue`), opens the local picker (`--resume`—excludes `-p` sessions unless you pass their session ID explicitly), launches a cloud session from a pushed GitHub branch (`claude --cloud "task"`), pulls a cloud session locally (`claude --teleport`), hands off to Desktop (`/desktop`), or keeps files local while controlling from web/mobile (`claude remote-control` / `/remote-control`). On a shared `CI` runner, extract `session_id` from `--output-format json` and pass `--resume <session_id>` instead of `--continue`.
- **`--worktree` (`-w`):** Spins up an isolated Git worktree so parallel Claude Code sessions can edit and test branches without file collisions.
- **`-p` (`--print`), `--include-partial-messages`, and `--input-format stream-json`:** Runs **headless, non-interactive mode** for Continuous Integration (`CI`) scripts (for example, `claude -p "Review diff" --output-format json`). Pair with `--json-schema '{...}'` for structured JSON, or `--include-partial-messages` / `--input-format stream-json` for streaming. **Critical `-p` gotchas:** (1) running `-p` on an untrusted folder **still executes project `hooks` and connects to `.mcp.json` servers without asking**—pass `--bare` (loads only settings files, skipping `CLAUDE.md`, hooks, skills, and plugins) or `--setting-sources user` on contributor branches; (2) `-p` **exits with code `0` even when tools were denied**—inspect **`permission_denials`** in the JSON `result` message.
- **`--allowedTools`:** Auto-approves matching tool patterns for the session without prompting (for example, `--allowedTools "Read,Bash(python -m unittest *)"`). **Exam trap:** `--allowedTools` is **not** an exclusive allowlist by itself—unlisted tools remain visible and follow normal permission evaluation.
- **`--tools` and `--disallowedTools`:** `--tools` restricts which built-in tools exist in the session at all (for example, `--tools "Read,Grep,Glob"` disables `Edit` and `Bash`). `--disallowedTools` explicitly removes named tools or MCP actions from model availability (for example, `--disallowedTools "mcp__github__push_files"`).
- **`--output-format stream-json --verbose`:** Emits Newline-Delimited JSON (`NDJSON`) streaming events for automated dashboards and log parsers. You must include `--verbose` whenever `stream-json` is paired with `-p`.
- **`claude plugin install` in fresh `CI` runners:** Declaring `enabledPlugins` or plugin references in `.claude/settings.json` activates plugins that are already installed, whereas a clean ephemeral `CI` container starts with an empty plugin cache. When a pipeline intentionally depends on team plugins (and therefore omits `--bare`), run `claude plugin install <plugin-name>` (after registering any private marketplace if needed) before running `claude -p`.

#### Plan Mode and Just-In-Time Navigation (Safe Refactoring Workflow)
Jumping straight into edits on an unfamiliar codebase risks breaking callers you have not seen yet. Use a two-step safe workflow:
1. **🗺️ Start in `plan` mode (read-only):** Claude Code uses fast `grep` and `glob` searches just in time—no heavy pre-indexed code tree required.
2. **✅ Approve, then switch to `acceptEdits`:** Review the step-by-step change plan before allowing any file writes.

#### All Six Permission Modes

Set the active permission mode with `--permission-mode <mode>`, persist a default via `permissions.defaultMode` in `settings.json`, or cycle interactively with `Shift+Tab` (note: `Shift+Tab` **never cycles into `dontAsk`**). Interactive terminal/VS Code sessions (`v2.1.283+`) default to `auto` when available (whereas `claude -p` starts in `default`), cloud web/mobile sessions never offer `bypassPermissions`, and `auto`'s classifier is **not a safety guarantee** (`deny` rules block in all modes, including `bypassPermissions`).

| Mode | File Edits | Shell / Tools | Best Exam Use Case |
|---|---|---|---|
| **`default`** | Prompts user | Prompts user | Interactive local work on sensitive repositories. |
| **`acceptEdits`** | Auto-approved | Prompts user | Fast interactive refactoring while reviewing shell commands. |
| **`plan`** | Blocked (read-only) | Blocked (read-only) | Exploring an unfamiliar legacy codebase before editing. |
| **`auto`** | Classifier-evaluated | Classifier-evaluated | Autonomous local runs (ignored in repo `settings.json`). |
| **`dontAsk`** | `allow` list only | `allow` list only | **Unattended CI** (pass `--allowedTools` on untrusted folders). |
| **`bypassPermissions`** | Auto-approved | Auto-approved | **Isolated containers only** (`PreToolUse` hooks still block). |

> **🔒 Security Boundary — No Repo Self-Escalation**
> **`permissions.defaultMode: "auto"` and `"bypassPermissions"` are ignored in project or local `.claude/settings.json` / `.claude/settings.local.json`.** Configure them only at the user or managed-policy level so a cloned repository cannot silently escalate its own permissions.

> **⚖️ `auto` vs. `dontAsk`**
> - **`auto`:** Delegates approval to a background classifier that evaluates action risk.
> - **`dontAsk`:** Uses zero classifier judgment and strictly denies every tool call missing from your explicit `allow` list.

- **`default`:** Prompts the user before file edits and shell commands. Use this mode for interactive local development on sensitive repositories.
- **`acceptEdits`:** Auto-approves file edits in the workspace while still prompting for shell commands. Use this mode for fast interactive refactoring where you still want to review shell commands.
- **`plan`:** Restricts the session to read-only exploration and planning, blocking file writes and state-changing commands. Use this mode for architectural investigation, diff review, or onboarding onto an unfamiliar repository.
- **`auto`:** Uses a background classifier to approve low-risk actions and block or prompt on risky ones. Use this mode for balanced autonomous local runs with classifier oversight.
- **`dontAsk`:** Auto-denies any tool call not already pre-approved in `allow` rules and never prompts. Use this mode for unattended `CI` automation where only explicitly allowlisted tools may run; on an untrusted `CI` folder, pass allow rules via `--allowedTools` or user or managed settings because repository-level allow rules are ignored until the folder is trusted.
- **`bypassPermissions`:** Skips all permission prompts (also available via `--dangerously-skip-permissions`). Use this mode **only** inside ephemeral, isolated containers or sandboxed `CI` runners.

> 🔑 **SDK & CLI Precedence Note:** In `claude-agent-sdk`, these exact modes map to `ClaudeAgentOptions(permission_mode="...")`. Deterministic `PreToolUse` hooks always run **before** `permission_mode`, so even `bypassPermissions` cannot override a `PreToolUse` `"deny"`. Two additional CLI subtleties frequently appear in troubleshooting questions: first, an exported `ANTHROPIC_MODEL` environment variable overrides the model configured in `settings.json`, so remove it if a project's model setting is ignored; second, referencing a file with `@filename` injects its content directly into context without making a tool call, meaning `PreToolUse` and `PostToolUse` tool hooks never see `@` file reads.

```bash
# INVALID: uses nonexistent CI flags (--batch, CLAUDE_HEADLESS) and unsafe bypassPermissions in shared CI
CLAUDE_HEADLESS=true claude \
  --batch "Audit src/api/orders.py for missing input validation" \
  --permission-mode bypassPermissions

# VALID: uses official headless -p flag, --bare for reproducible CI, dontAsk least-privilege, and JSON output
claude -p "Audit src/api/orders.py for missing input validation" \
  --bare \
  --permission-mode dontAsk \
  --allowedTools "Read,Grep,Glob" \
  --output-format json
```

**Why valid is better:** `-p` is the only valid non-interactive entrypoint. Flags like `--batch` and `CLAUDE_HEADLESS=true` do not exist. Adding `--bare` skips local hooks and `CLAUDE.md` for deterministic CI runs. Finally, `--permission-mode dontAsk` enforces strict allowlist least privilege instead of `bypassPermissions` on shared runners.

For how the five surfaces (`CLI`, Desktop, `IDE`, Web, and Mobile) differ in config access, approval UX, and worktree/background behavior, see the surfaces table in [Section 3](#3-core-mental-model-five-surfaces-config-precedence--extension-layers).

*Reference: [Claude Code Official Documentation](https://code.claude.com/docs/en/).*

---

### 4.2 Claude Code Customization and Extension: Hooks, Rules, Skills, Subagents, and Plugins

Choosing the wrong extension mechanism wastes context tokens or fails to enforce rules deterministically. For example, putting a 400-line Python guide in `./CLAUDE.md` pollutes every TypeScript session, while putting a security ban in `./CLAUDE.md` only advises the model instead of enforcing it.

| Mechanism | File / Manifest Location | Trigger & Context Behavior | Best Fit |
|---|---|---|---|
| **Skill** | Stored in `SKILL.md` using `YAML` frontmatter, instructions, and optional `scripts/` or `references/` directories. | **Lazy-loaded:** only metadata loads at startup, and full instructions load when relevant or invoked. Add `context: fork` to run in an isolated subagent context. | Best suited for portable, multi-step domain workflows or team runbooks shared across repositories. |
| **Plugin** | Defined by `.claude-plugin/plugin.json`, which bundles skills, hooks, commands, agents, and `.mcp.json`. | Packaged as a versioned bundle installed across teams or marketplaces. | Best suited for one-command distribution of a complete team toolkit across many repositories. |
| **Rules File** | Stored in `.claude/rules/*.md` and supports `YAML` `paths:` globs. | Automatically loaded **only** when matching file paths are touched, or always loaded if no `paths:` filter is set. | Best suited for path-scoped coding conventions (for example, `paths: ["src/api/**/*.py"]`). |
| **Hook** | Configured in `.claude/settings.json` (supporting `PreToolUse`, `PostToolUse`, `Stop`, `StopFailure`, `UserPromptSubmit`, `SessionStart`, `SessionEnd`, `PermissionRequest`, `PermissionDenied`, `Setup`, and `PreSkillShellCommand`). | Executes deterministically via a shell command, Hypertext Transfer Protocol (`HTTP`) endpoint, `MCP` tool, or prompt/subagent evaluator; **exit code `2`** with `stderr` blocks the tool call. | Best suited for mandatory guardrails, such as blocking `git push --force` or auto-running a formatter after edits. |
| **Subagent** | Defined in `.claude/agents/*.md` with `YAML` frontmatter for `tools`, `model`, and `permissionMode`. | Runs in an isolated context window with restricted tools and returns a concise summary to the parent. | Best suited for noisy codebase searches, security audits, or parallel reviews without context bloat. |
| **Slash Command** | Defined in `.claude/commands/*.md`. | Requires explicit `/command` invocation by the developer and supports `$ARGUMENTS`. | Best suited for repeatable user-triggered prompt shortcuts (for example, `/release-notes`). |

Three extension nuances appear frequently on the exam:
- **Forked, Human-Only, & Model-Only Skills (`context: fork`, `disable-model-invocation: true`, `user-invocable: false`):** By default, a `SKILL.md` runs in your active conversation context and can be auto-triggered by Claude. Add `context: fork` to run it in an isolated subagent context; set `disable-model-invocation: true` (for example, on `/prod-deploy`) so only engineers can invoke it manually; or set **`user-invocable: false`** for background knowledge that only Claude invokes (hidden from `/`). Reference bundled scripts via **`${CLAUDE_SKILL_DIR}`**. Note that custom slash commands are unified under `.claude/skills/<name>/SKILL.md` (creating `/name` with `$ARGUMENTS`).
- **Path-Scoped Monorepo Rules (`.claude/rules/*.md`):** `paths:` is the **only** frontmatter field read in `.claude/rules/*.md` (such as `paths: ["**/*.test.ts"]`). It loads automatically across all matching packages whenever Claude reads or edits a matching file and stays out of context otherwise.
- **Subagent Context Isolation (`.claude/agents/*.md`):** Subagents start with a fresh context window and obey their own `tools`, `model`, `skills`, and `permissionMode` frontmatter (include `"use proactively"` in `description` to encourage delegation). They return only a concise final summary to the parent agent.
- **Plugin Packaging Traps (`.claude-plugin/plugin.json`):** Only `plugin.json` (and `marketplace.json`) belongs inside `.claude-plugin/`—components (`skills/`, `agents/`, `hooks/hooks.json`) **must live at the plugin root** or they will not load. Plugin `name` becomes a namespace prefix (`/my-team:add-migration`), scripts must use **`${CLAUDE_PLUGIN_ROOT}/...`**, plugin-root `CLAUDE.md`/rules are **not** loaded, and **plugin subagents ignore `hooks`, `mcpServers`, and `permissionMode`**. Validate and test locally with `claude plugin validate ./dir`, `claude --plugin-dir ./dir`, and `/reload-plugins`, and bump `version` on each release (or omit it so git commit controls updates) to avoid static-version cache staleness.

```yaml
# INVALID: putting a 400-line Python guide or a security ban in ./CLAUDE.md (bloats every session & is non-deterministic)
# VALID: scope style rules by path (.claude/rules/*.md) and isolate heavy workflows with context: fork
# .claude/skills/db-audit/SKILL.md
---
name: db-audit
description: Audit SQL migrations for locking or destructive Data Definition Language (DDL) before merge.
context: fork
---
```

**Why valid is better:** Keep `./CLAUDE.md` lean and move heavy workflows into a forked `SKILL.md` to avoid polluting unrelated sessions with 400 lines of context. Pair that with `PreToolUse` exit-code-`2` hooks for hard bans so security gates are enforced deterministically.

> **Exam Perspective:** Choose **Rules (`paths:`)** for file-type conventions and **Skills** (`SKILL.md`) for reusable multi-step workflows. Use **Hooks (`exit 2`)** for deterministic gates that must never be skipped. Pick **Subagents** for isolated noisy searches, **Slash Commands** for explicit `/cmd` shortcuts, and **Plugins** to distribute the whole bundle to teams.

*Reference: [Claude Code Official Documentation](https://code.claude.com/docs/en/).*

With the six extension mechanisms clear, let's put them into practice with minimal and production-ready configuration examples you can test immediately.

---

## 5. Progressive Worked Examples (CLI, JSON, & Python 3.12+)

### Example 1: Minimal Hello World (`CLAUDE.md`, Path-Scoped Rule, and Headless `CI` Command)

Keep root `./CLAUDE.md` short and move language-specific conventions into `.claude/rules/`:

```markdown
<!-- ./CLAUDE.md -->
# Repository Invariants
- Run tests with: `python -m unittest discover -s tests`
- Never commit `.env` files or API keys.
```

```markdown
<!-- ./.claude/rules/fastapi.md -->
---
paths:
  - "backend/**/*.py"
---
# FastAPI Service Rules
- Validate all request payloads with Pydantic v2 models.
- Never return raw database exceptions in HTTP 500 responses.
```

To run a non-interactive Pull Request (`PR`) review in `CI` and parse the single final JSON output:

```bash
# EXAM: -p runs headless, dontAsk denies unapproved tools, --allowedTools works even on untrusted checkouts,
# and --output-format json emits session_id for --resume. Check permission_denials in JSON: -p exits 0 on denials!
claude -p "Review the staged git diff for security issues." \
  --permission-mode dontAsk \
  --allowedTools "Read,Grep,Glob" \
  --output-format json
```

For real-time `NDJSON` streaming in a `CI` dashboard, remember `--verbose`:

```bash
# EXAM: --verbose is REQUIRED whenever stream-json is paired with -p
claude -p "Run unit tests and summarize failures." \
  --permission-mode dontAsk \
  --output-format stream-json --verbose
```

To lock down both **which tools exist** (`--tools`) and **which commands auto-approve without prompting** (`--allowedTools`) in a `CI` run:

```bash
# EXAM: --tools restricts available built-ins; --allowedTools pre-approves patterns without prompting
claude -p "Inspect failing tests and summarize root causes." \
  --tools "Read,Grep,Glob,Bash" \
  --allowedTools "Read,Grep,Glob,Bash(python -m unittest *)" \
  --permission-mode dontAsk
```

### Example 1B: Session Management Scenarios (Commands, Effects, and Response Output)

Instead of guessing which flag or slash command fits a workflow, use these concrete session-management commands and check what each one does to your conversation state and workspace:

```bash
# 1. Continue recent session or resume by picker, ID, /rename name, .jsonl path, or PR
claude -c                                    # Short for --continue in current directory
claude --resume                              # Interactive picker (-r <id> | "auth-refactor" | path.jsonl)
claude --from-pr 142                         # Filter picker to sessions linked to PR #142 (or URL)

# 2. Fork a session without mutating history, or isolate parallel branches in Git worktrees
claude --resume sess_01J9X8K2 --fork-session -p "Try refactoring with async generators instead."
claude -w feature-oauth                      # Short for --worktree (parallel isolated branch)

# 3. Reproducible headless CI run (ignores local CLAUDE.md, hooks, skills, plugins)
claude -p "Run schema validation." --bare --permission-mode dontAsk --max-turns 4 --max-budget-usd 0.50 --output-format json

# 4. Register MCP servers by scope (project -> ./.mcp.json; user/local -> ~/.claude.json)
claude mcp add --scope project postgres-readonly -- uvx mcp-server-postgres --readonly
claude mcp add --scope user personal-notes -- uv run notes_mcp.py
claude mcp list

# 5. Disable all tools (--tools "") or block specific subcommands and MCP tools (--disallowedTools)
claude -p "Explain this function" --tools "" --permission-mode dontAsk
claude -p "Run tests" --allowedTools "Read,Bash(python -m unittest *)" --disallowedTools "Bash(rm *),mcp__github__push_files" --permission-mode dontAsk
```

**Interactive session hygiene commands:**
- **🧹 `/clear`:** Use when switching to an **unrelated** task so stale debugging context cannot bias the new task.
- **🗜️ `/compact`:** Use when continuing the **same** long task to summarize older turns in place and free tokens.
- **📊 `/context` / `/cost`:** Inspect remaining context window space and session spend.
- **🔄 After a `git rebase` or major rewrite:** Do **not** resume an old session silently—start a fresh session with a concise summary so stale line numbers do not mislead edits.

#### What Headless `claude -p --output-format json` Returns & What to Check

When a `CI` script runs `claude -p ... --output-format json`, stdout emits a single JSON result object once the agent loop finishes. By contrast, `--output-format stream-json --verbose` emits one `NDJSON` object per event, ending with `"type": "result"`:

```json
{
  "type": "result",
  "subtype": "success",
  "is_error": false,
  "duration_ms": 4820,
  "num_turns": 3,
  "result": "No SQL injection issues found in src/api/orders.py.",
  "session_id": "sess_01J9X8K2",
  "total_cost_usd": 0.0114
}
```

**What your `CI` script or Python harness should check:**
- **Check `is_error` and `subtype`:** Verify `is_error is False` and `subtype == "success"` (not `"error_max_turns"` or `"error_during_execution"`).
- **Capture `session_id` for follow-ups:** Store `session_id` if a subsequent pipeline step needs `--resume <session_id>` or `--fork-session`.
- **SDK parity (`claude-agent-sdk`):** In Python, pass `resume=session_id` (and `fork_session=True` to branch) inside `ClaudeAgentOptions(resume=session_id, fork_session=True)` to achieve the exact same session-resume and fork behavior programmatically.

### Example 2: Production `.claude/settings.json` (Permissions + Exit-Code-2 Hook), `.mcp.json`, `SKILL.md`, and Plugin Manifest

#### 1. `.claude/settings.json` (Path Permissions, MCP Filtering, Sync `PreToolUse` & Async `PostToolUse` Hooks)
This configuration demonstrates four distinct controls in one file: read-only access to `config/**` (`Read` allowed, `Edit` denied), hiding specific or wildcard MCP tools (`mcp__slack__*`), blocking `git push --force` synchronously via a `PreToolUse` hook (exit code `2` with `stderr`), and running tests asynchronously in a background `PostToolUse` hook (`"async": true`):

```json
{
  "permissions": {
    "allow": [
      "Read(src/**)",
      "Edit(src/**)",
      "Read(config/**)",
      "Bash(python -m unittest *)"
    ],
    "deny": [
      "Edit(config/**)",
      "Read(.env*)",
      "Bash(rm -rf *)",
      "Bash(curl * | bash)",
      "mcp__github__delete_file",
      "mcp__slack__*"
    ]
  },
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "python \"$CLAUDE_PROJECT_DIR/.claude/hooks/block_force_push.py\""
          }
        ]
      }
    ],
    "PostToolUse": [
      {
        "matcher": "Write|Edit",
        "hooks": [
          {
            "type": "command",
            "command": "./run-tests.sh",
            "async": true
          }
        ]
      }
    ]
  }
}
```

**Three high-yield exam distinctions in this config:**
- **Read-only vs. inaccessible paths:** `Read(config/**)` in `allow` paired with `Edit(config/**)` in `deny` lets Claude *inspect* configuration files while blocking built-in edits. By contrast, `Read(.env*)` in `deny` blocks **both reading and editing**. Remember that Claude Code's built-in Operating System (`OS`) sandbox covers `Bash` commands only, so pair permission rules with sandboxing when defending against arbitrary shell scripts.
- **MCP filtering vs. lazy loading:** Denied MCP rules (`mcp__github__delete_file` and wildcard `mcp__slack__*`) **hide tools from the model** instead of prompting for approval. Disconnecting an entire server just to hide two tools is too broad—prefer per-tool deny rules when some tools remain useful, or subagent `tools:` allowlists when only specialized agents need access. When MCP tool definitions grow large (~10% of the context window in Claude Code), Claude Code can also **lazy-load** deferred MCP tool schemas and discover them on demand via tool search; use `/context` to inspect MCP token usage and `/mcp` to check server connections.
- **Sync `PreToolUse` vs. async `PostToolUse` & `asyncRewake`:** Leave `"async"` unset (synchronous) on `PreToolUse` when the hook must block or modify an action before it runs. Set `"async": true` on `PostToolUse` command hooks when work (such as test suites) should run in the background without blocking Claude. Async hooks **cannot retroactively block** an action; their output arrives on the next conversation turn (and normally waits if the session is idle). If a background hook must wake Claude immediately on failure, use `asyncRewake` (which wakes Claude when the hook exits with code `2`).

And the accompanying Python 3.12+ hook script (`.claude/hooks/block_force_push.py`), invoked via `$CLAUDE_PROJECT_DIR` so subdirectory working-directory changes do not break the path:

```python
import json
import re
import sys

# Matches force flags, -f, and +refspec pushes while allowing safe --force-with-lease.
# Note: production hooks should tokenize and parse shell arguments carefully (e.g., quotes/aliases).
_FORCE_PUSH_RE = re.compile(r"\bgit\b.*\bpush\b.*(\s--force(?!-with-lease)\b|\s-f\b|\s\+[^\s]+)")


def main() -> int:
    """Block git force-push commands deterministically via exit code 2 and stderr."""
    # Claude Code pipes the PreToolUse hook event payload as JSON on stdin
    payload = json.load(sys.stdin)
    command = str(payload.get("tool_input", {}).get("command", ""))
    if _FORCE_PUSH_RE.search(command):
        # Write the rejection reason to stderr so Claude sees why the call was blocked
        print("Blocked: force-push is prohibited by repository policy.", file=sys.stderr)
        return 2  # Exit code 2 (not 1) deterministically blocks the tool call in Claude Code
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

#### 2. `.mcp.json` (Project-Shared `MCP` Server Configuration)
Commit `.mcp.json` at the repository root so every developer and `CI` runner connects to the same `MCP` servers:

```json
{
  "mcpServers": {
    "postgres-readonly": {
      "command": "uvx",
      "args": ["mcp-server-postgres", "--readonly"],
      "env": {
        "DATABASE_URL": "${READONLY_DB_URL}"
      }
    },
    "internal-docs": {
      "type": "http",
      "url": "https://mcp.internal.example.com/v1"
    }
  }
}
```

#### 3. `SKILL.md` (Lazy-Loaded, Forked Team Workflow)
Place reusable runbooks in `.claude/skills/db-migration/SKILL.md` (using `context: fork` so dry-run test output stays isolated in a subagent context):

```markdown
---
name: db-migration
description: Safe schema migration workflow with dry-run validation and rollback script generation.
context: fork
---
# Database Migration Runbook
1. Generate a reversible migration script in `migrations/`.
2. Run `python -m unittest tests/test_migrations.py` before proposing completion.
3. Never run destructive `DROP TABLE` statements without an explicit human approval ticket.
```

#### 4. Subagent & Slash Command (`.claude/agents/*.md` and `.claude/commands/*.md`)
Use a Subagent for read-only, context-isolated audits, and a Slash Command for explicit developer-triggered shortcuts with `$ARGUMENTS`:

```markdown
<!-- .claude/agents/security-auditor.md -->
---
name: security-auditor
description: Read-only security reviewer for diffs and dependency manifests. Use proactively on PR reviews.
tools: Read, Grep, Glob
permissionMode: plan
---
Inspect the requested files for hardcoded secrets, unsafe shell calls, and Structured Query Language (`SQL`) injection. Return a concise bulleted report with file paths and line numbers.
```
*(Note: `permissionMode` in agent frontmatter works for repo `.claude/agents/*.md` subagents, but is **ignored**—along with `hooks` and `mcpServers`—inside packaged plugins.)*

```markdown
<!-- .claude/commands/release-notes.md -->
Summarize all commits and pull requests since tag `$ARGUMENTS` into Added, Fixed, and Breaking Changes sections.
```

#### 5. `.claude-plugin/plugin.json` (Versioned Team Distribution)
Bundle skills, hooks, commands, subagents, and `.mcp.json` into a single installable Plugin:

```json
{
  "name": "acme-platform-toolkit",
  "version": "1.2.0",
  "description": "Standard security hooks, migration skill, and read-only MCP servers for Acme services.",
  "skills": ["./skills/"],
  "hooks": "./hooks/hooks.json",
  "mcpServers": "./.mcp.json"
}
```

✅ **Why this works:** Splitting root invariants (`CLAUDE.md`), path-scoped rules (`.claude/rules/`), lazy-loaded runbooks (`SKILL.md`), deterministic enforcement (`.claude/settings.json` hooks), and shared distribution (`.claude-plugin/plugin.json`) keeps context lean while enforcing security deterministically.

> **TypeScript / Node.js Parity (`@anthropic-ai/sdk` & CI Tooling):** In polyglot or TypeScript repositories, the exact same `.claude/` configuration files and `claude -p ... --output-format json` flags apply unchanged. The exit-code-2 hook contract also stays identical. For example, `node .claude/hooks/block_force_push.mjs` calls `process.exit(2)` after `console.error(...)`. TypeScript services that invoke the Messages API directly via `@anthropic-ai/sdk` can parse the headless JSON output alongside standard CI steps.

### Hands-On Labs: Precedence, Hooks, and Headless CI Exercises

Practice all Domain 3 configuration, hook, and CI scenarios directly in the interactive [`D3-Claude-Code-Practice.ipynb`](../Notebooks/D3-Claude-Code-Practice.ipynb) notebook (**Part 1** runs live rule-adherence calls first when configured; **Part 2** runs 100% offline at the end, with full source on [GitHub](https://github.com/dip4k/claude_cert_developer_foundation_prep)):

- **Lab 1 — Live Rule Adherence & Offline Precedence / Headless `CI` Validator (Part 1 Step 1.1; Part 2 Steps 2.1, 2.4–2.5, 2.7):** Merge 4 persistent scopes (plus CLI flags = 5 runtime layers) of `settings.json` and validate `claude -p` command flags (`--bare`, `--resume`, `--output-format json` vs. `stream-json --verbose`, and `dontAsk`).
- **Lab 2 — Path-Scoped Rules, `SKILL.md` Fork & `.mcp.json` Audit (Part 2 Steps 2.2–2.3, 2.8):** Match `.claude/rules/*.md` `paths:` globs, check `SKILL.md` `context: fork` and `disable-model-invocation: true`, and audit `.mcp.json` for `"type": "http"` and `${GITHUB_TOKEN}` env expansion.
- **Lab 3 — Exit-Code-2 `PreToolUse` Hook & Trace Triage (Part 2 Steps 2.6, 2.9):** Verify shell exit codes (`0` allow vs. `2` deterministic block with `stderr` feedback) and debug headless `CI` config traces.

---

## 6. Decision Frameworks & Constraint-Flip Scenarios

When choosing a Claude Code extension mechanism, ask yourself two simple questions. First, **does this rule need to be enforced in code every single time**? Second, **how widely should it be shared across teams**?

### Extension Mechanism Quick Selector
For the full comparison of all six extension mechanisms (**Hook**, **Rules File**, **Skill**, **Subagent**, **Slash Command**, and **Plugin**), see the selector table in [Section 4.2](#42-claude-code-customization-and-extension-hooks-rules-skills-subagents-and-plugins). Ask two questions: does the rule require deterministic code enforcement (`PreToolUse` exit `2`), and should it be scoped to one repo or packaged as a multi-repo Plugin?

### Constraint-Flip Scenarios: How CI, Team Sharing, or Security Flips the Config

1. **Flip 1 — Unattended `CI` With Strict Allowlist:**
   Suppose a `CI` job runs without a human at the keyboard on a shared runner, rather than an isolated disposable container. If only allowlisted commands may execute, **flip from `bypassPermissions` to `dontAsk`**. Pair it with an explicit `allow` list in `.claude/settings.json`.
2. **Flip 2 — Same-Repo Parallel Tasks:**
   Suppose you need Claude Code to implement a feature on `branch-a` while reviewing a bugfix on `branch-b` in the same repository. **Launch with `--worktree` (`-w`)** so each session operates in an isolated Git working tree.
3. **Flip 3 — Task Switch vs. Long Single Task:**
   *If* you finish debugging authentication and start an unrelated database migration in the same terminal, **run `/clear`** (not `/compact`) so old authentication context does not bias migration decisions.
4. **Flip 4 — Single-Repo Rules to Multi-Repo Toolkit:**
   Suppose three Skills, two Hooks, and an `.mcp.json` must stay synchronized across 15 microservice repositories. **Package them as a versioned Plugin** (`.claude-plugin/plugin.json`) instead of copy-pasting files into each repo.

### Exam-Day Scenario-to-Action Triage

| Exam Scenario Clue | Exact `v1.1` Engineering Direction |
|---|---|
| Unattended `CI` job on a shared runner with a strict allowlist. | Use **`dontAsk`** paired with an explicit `allow` list in `.claude/settings.json` (`--allowedTools` or user/managed settings on untrusted `CI` checkouts). |
| Parallel feature and bugfix work in the same Git repo. | Launch separate sessions with **`--worktree` (`-w`)** for isolated working trees. |
| Switching to an unrelated task in the same terminal. | Run **`/clear`** (not `/compact`) so old context does not bias the new task. |
| Team-wide build/test conventions vs. personal local notes. | Commit **`./CLAUDE.md`** for the team; keep personal notes in **`./CLAUDE.local.md`**. |
| User global preferences/hooks vs. user-scoped `MCP` servers. | Put preferences/hooks in **`~/.claude/settings.json`** and user `MCP` state in **`~/.claude.json`**. |
| Rule must block a dangerous command deterministically. | Use a **`PreToolUse` hook** (exit `2` blocks execution), not just `CLAUDE.md` prose. |
| Bundle Skills, Hooks, Commands, and `.mcp.json` across 15 repos. | Package and distribute as a **versioned Plugin** (`.claude-plugin/plugin.json`). |

---

## 7. Failure Modes & Troubleshooting

If a Claude Code session hangs in Continuous Integration or silently ignores a configuration file, the issue almost always comes down to permission modes, precedence order, or hook exit codes. Use this troubleshooting guide to pinpoint the fix quickly.

- **`CI` job hangs indefinitely waiting for user input:**
  - **Likely cause:** The headless `-p` run defaulted to `default` or `acceptEdits` permission mode, which pauses for interactive approval.
  - **Evidence to inspect:** Check the `CI` runner logs for an unanswered permission prompt.
  - **Diagnosis and fix:** Unattended `CI` cannot answer interactive prompts, so pass `--permission-mode dontAsk` with an explicit `allow` list (or use `bypassPermissions` only inside an isolated container).
  - **Exam trap:** Candidates often run `claude -p "..."` without setting a non-interactive permission mode, causing the pipeline to hang until it times out.
- **`claude -p "..." --output-format stream-json` exits with a CLI error:**
  - **Likely cause:** The command is missing the `--verbose` flag required by `stream-json` in `-p` mode.
  - **Evidence to inspect:** Check `stderr` for a CLI usage error mentioning `--verbose`.
  - **Diagnosis and fix:** Because `stream-json` in headless `-p` mode requires `--verbose`, add `--verbose` (`claude -p "..." --output-format stream-json --verbose`) or switch to `--output-format json`.
  - **Exam trap:** Candidates often assume `stream-json` works standalone with `-p`, even though the CLI rejects it unless `--verbose` is also passed.
- **Developer's `.claude/settings.local.json` `allow` rule fails to permit `curl | bash`:**
  - **Likely cause:** The Enterprise Managed Policy contains an explicit `deny` rule for that command.
  - **Evidence to inspect:** Inspect the `/permissions` output and the Enterprise Managed Policy configuration.
  - **Diagnosis and fix:** Precedence is Enterprise > CLI Flags > Local > Project > User, and **`deny` always wins**, so respect the organization-wide `deny` rule or request an Enterprise policy exception.
  - **Exam trap:** Candidates sometimes think local `.claude/settings.local.json` overrides an Enterprise `deny` rule, when in reality no lower tier can weaken a higher-tier `deny`.
- **Claude ignores Python style rules or wastes 5,000 tokens on React tasks:**
  - **Likely cause:** A 400-line Python guide was placed in the root `./CLAUDE.md` file instead of a path-scoped rules file.
  - **Evidence to inspect:** Check the size and token usage of `./CLAUDE.md` using `/context`.
  - **Diagnosis and fix:** Root `CLAUDE.md` loads unconditionally on every session, so move Python rules to `.claude/rules/python.md` with `paths: ["**/*.py"]` so they load only when Python files are touched.
  - **Exam trap:** Putting language-specific guides in root `./CLAUDE.md` bloats unrelated sessions and crowds out relevant context.
- **Hook script runs, prints an error, yet Claude still executes the blocked command:**
  - **Likely cause:** The hook exited with code `1` (or `0`) instead of exit code `2`.
  - **Evidence to inspect:** Inspect the hook script return code and `stderr` output.
  - **Diagnosis and fix:** In Claude Code, **exit code `2`** is required to block a `PreToolUse` call, so return exit code `2` and write the block reason to `stderr`.
  - **Exam trap:** Returning exit code `1` signals a non-blocking hook error rather than a deterministic block, so Claude proceeds with the tool call.
- **Plugins declared in `.claude/settings.json` (`enabledPlugins`) do not load in a fresh `CI` container:**
  - **Likely cause:** The ephemeral `CI` container has not installed the plugin package yet, or the pipeline passed `--bare` to `claude -p`.
  - **Evidence to inspect:** Check the `CI` setup steps for `claude plugin install` and inspect the `claude -p` command flags for `--bare`.
  - **Diagnosis and fix:** Declaring `enabledPlugins` in `.claude/settings.json` enables already-installed plugins rather than downloading them automatically; run `claude plugin install <plugin-name>` on the clean runner before `claude -p`, and omit `--bare` whenever team plugins or repository hooks are required.
  - **Exam trap:** Candidates often assume committing `enabledPlugins` inside `.claude/settings.json` automatically provisions plugins inside clean `CI` containers, or they pass `--bare` and accidentally disable the plugins they just installed.
- **Project model setting in `.claude/settings.json` is ignored at runtime:**
  - **Likely cause:** An exported `ANTHROPIC_MODEL` environment variable (CLI and environment layer, precedence tier 2) overrides the model configured in repository or user `settings.json` (tiers 3 through 5).
  - **Evidence to inspect:** Check the shell or `CI` environment for `ANTHROPIC_MODEL` and compare against `/model`.
  - **Diagnosis and fix:** Unset `ANTHROPIC_MODEL` in the shell or pass `--model` explicitly for the session.
  - **Exam trap:** Candidates frequently edit `.claude/settings.json` repeatedly without checking whether `ANTHROPIC_MODEL` is exported in their terminal profile or `CI` runner environment.
- **A `PreToolUse` `Read` hook never runs when a prompt attaches a sensitive file with `@filename`:**
  - **Likely cause:** Referencing `@filename` in a prompt injects file contents directly into context without invoking the `Read` tool.
  - **Evidence to inspect:** Review the session transcript for `@` file mentions versus `Read` tool-use events.
  - **Diagnosis and fix:** Because `PreToolUse` and `PostToolUse` hooks fire only on tool calls, pair `PreToolUse` hooks with `permissions.deny` rules (or repository and operating-system access boundaries) rather than relying solely on tool hooks to intercept `@` mentions.
  - **Exam trap:** Candidates often assume a `PreToolUse` `Read` hook inspects every file brought into context, overlooking that `@filename` bypasses the `Read` tool call path.

Even when you know the failure modes, exam questions often test closely paired mechanisms side by side—let's contrast the most commonly confused pairs next.

---

## 8. What Candidates Commonly Confuse

For core Domain 3 look-alikes (`/clear` vs. `/compact`, `dontAsk` vs. `bypassPermissions`, `Skill` vs. `Rules` vs. `Subagent`, and `CLAUDE.md` vs. `Hook`), see [Exam Distractors & Look-Alike Pairs (Domain 3)](../Cheat-Sheets/Exam-Distractors-and-Lookalikes.md#domain-3-claude-code-8). The table below highlights the remaining file-scope and packaging pairs specific to this guide:

| Concept A | Concept B | Difference | How to identify in a scenario | Memory aid |
|---|---|---|---|---|
| **`~/.claude/settings.json`** | **`~/.claude.json`** | `~/.claude/settings.json` holds user global preferences, permissions, and hooks; `~/.claude.json` holds internal CLI state, auth, and user or local `MCP` servers. | Look for *"global permissions/hooks"* (`settings.json`) versus *"user-scoped `MCP` server or auth state"* (`~/.claude.json`). | Store user preferences and hooks in `settings.json`, and keep internal state and user-scoped `MCP` servers in `.claude.json`. |
| **`./CLAUDE.md`** | **`./CLAUDE.local.md`** | `./CLAUDE.md` is committed and shared with the team; `./CLAUDE.local.md` is gitignored for personal repo-specific notes. | Look for *"team build/test conventions"* (`CLAUDE.md`) versus *"personal local ports or private notes"* (`CLAUDE.local.md`). | Commit `CLAUDE.md` for the whole team, and keep personal machine-specific notes in `CLAUDE.local.md`. |
| **Slash Command** | **Plugin** | Slash Command (`.claude/commands/*.md`) is a single repo-local `/shortcut`; Plugin (`.claude-plugin/plugin.json`) packages skills, hooks, commands, and `.mcp.json` across repos. | Look for *"distribute across 12 team repos"* to identify a Plugin. | Use a Slash Command for a single repo-local shortcut, and use a Plugin to distribute a versioned bundle across repositories. |

### 8.1 4-Step MCQ Decision Process

1. **Identify the domain focus:** Decide whether the question tests interactive/headless **operation** (surfaces, permissions, `CLAUDE.md` precedence) or **customization/extension** (Skill, Hook, Rules, Subagent, Slash Command, Plugin).
2. **Check determinism and scope:** Ask if the rule must execute deterministically in code (Hook) and whether the workflow is personal, single-repo, or multi-repo (Plugin).
3. **Select the matching mechanism:** Pick `dontAsk` + allowlist for shared `CI`, `/clear` for unrelated task switches, `--worktree` for parallel branches, and the right config file scope.
4. **Verify packaging and precedence:** Confirm that managed/project/local precedence and plugin bundling match the team distribution requirement.

### 8.2 Common Mistakes That Cost Marks

1. **`bypassPermissions` is unsafe on shared `CI` runners:** Use `dontAsk` with an explicit `allow` list whenever an unattended runner is not a disposable sandbox.
2. **`CLAUDE.md` is guidance, not a hard security gate:** Use a `PreToolUse` hook (exit `2`) when an action must never execute.
3. **`/compact` is for continuing the same task, not switching tasks:** Run `/clear` before starting an unrelated task so stale assumptions do not leak.
4. **`~/.claude/settings.json` and `~/.claude.json` serve different roles:** Global preferences and hooks live in `settings.json`, while auth and user-scoped `MCP` configs live in `~/.claude.json`.
5. **Copy-pasting `.claude/` files across 15 repos creates drift:** Package shared Skills, Hooks, Commands, and `.mcp.json` into a versioned Plugin.
6. **Cloud sessions (`claude.ai/code`) do not read local `~/.claude/`:** Cloud runs start from a fresh repository clone; commit shared team rules and write personal preferences from the cloud environment's setup script.
7. **Missing `"type": "http"` in `.mcp.json` fails silently with exit `0`:** Inspect the `system/init` event in `--output-format stream-json --verbose` and fail `CI` whenever `mcp_server_errors` is non-empty (such as `url_missing_type`):

```json
{
  "type": "system",
  "subtype": "init",
  "mcp_server_errors": [{"server": "internal-docs", "error": "url_missing_type"}]
}
```

**Quick Exam-Trap Pairs (`✗` vs. `✓`):**
- ✗ Pulling cloud Web sessions with `claude --resume`. → ✓ Use `claude --teleport` (`--resume` lists local sessions only).
- ✗ Running `claude -p` without `--bare` on untrusted contributor branches. → ✓ Pass `--bare` or `--setting-sources user`, and check `permission_denials` in JSON `result`.
- ✗ Placing `skills/`, `agents/`, or `hooks/` inside `.claude-plugin/`. → ✓ Put components at the plugin root; only `plugin.json` goes inside `.claude-plugin/`.
- ✗ Relying on `permissionMode` in a plugin subagent. → ✓ Plugin subagents ignore `hooks`, `mcpServers`, and `permissionMode`.

### 8.3 Split-Pane Exam Drills (Bug-Hunt Code + Dense-Prose Option Diff)

On the exam, many Domain 3 items present a split-pane view: a configuration or workflow artifact on the left and subtle behavioral questions or nearly identical prose paragraphs on the right. Practice both drills below without peeking at the answer keys first.

#### Drill A — 35-Line Multi-Bug CI and Config Walkthrough

Inspect the Continuous Integration workflow, repository `.claude/settings.json`, and `PreToolUse` hook script below. It runs inside a clean container drawn from a shared runner pool and is expected to load the team security plugin, stream progress events, follow up on the same PR session, and block `git push --force`. Identify all **five** defects before opening the answer key.

```yaml
# 1. .github/workflows/claude-review.yml (clean container in shared CI pool)
jobs:
  review:
    runs-on: shared-ephemeral-runner
    steps:
      - uses: actions/checkout@v4
      - name: Run headless review (expects enabledPlugins and PreToolUse hook)
        run: |
          claude -p "Review PR diff and verify migrations" \
            --bare \
            --permission-mode dontAsk \
            --output-format stream-json
      - name: Follow-up check on same PR
        run: claude --continue -p "Re-check modified SQL files"

# 2. .claude/settings.json (committed in repository)
{
  "enabledPlugins": { "acme-security@acme-marketplace": true },
  "permissions": {
    "defaultMode": "bypassPermissions",
    "allow": ["Read", "Grep", "Glob", "Bash(python -m unittest *)"]
  },
  "hooks": {
    "PreToolUse": [
      { "matcher": "Bash", "hooks": [{ "type": "command", "command": "python .claude/hooks/block_push.py" }] }
    ]
  }
}

# 3. .claude/hooks/block_push.py
import json, sys
cmd = str(json.load(sys.stdin).get("tool_input", {}).get("command", ""))
if "push --force" in cmd or "push -f" in cmd:
    print("Blocked: force-push is prohibited.", file=sys.stderr)
    raise SystemExit(1)
```

<details>
<summary>Reveal Bug-Hunt Answer Key (5 Defects & Exact Fixes)</summary>

1. **Lines 10 and 18 (`--bare` flag paired with missing `claude plugin install`):** Passing `--bare` skips repository hooks, skills, plugins, and `CLAUDE.md`, silently disabling both `enabledPlugins` and the `PreToolUse` hook. Moreover, declaring `"enabledPlugins"` in `.claude/settings.json` does not download plugins onto a clean `CI` container—remove `--bare` when team plugins and hooks must run, and add an explicit `claude plugin install acme-security@acme-marketplace` step (after registering the marketplace if external) before invoking `claude -p`.
2. **Line 12 (`--output-format stream-json` without `--verbose`):** In headless `-p` mode, `--output-format stream-json` fails with a CLI error unless `--verbose` is passed alongside it. Add `--verbose` for streaming `NDJSON`, or switch to `--output-format json` if the workflow needs a single JSON payload containing `session_id`.
3. **Line 14 (`claude --continue` on a shared runner pool without headless permission flags):** On a shared `CI` runner pool, `--continue` blindly picks up the most recent session in that checkout directory rather than guaranteeing continuity with step 1, and omitting `--permission-mode dontAsk` causes the follow-up `-p` command to hang waiting for approval. Capture `session_id` from step 1 (`--output-format json`) and run `claude --resume "$SESSION_ID" -p "Re-check modified SQL files" --permission-mode dontAsk --allowedTools "Read,Grep,Glob"` (adding `--fork-session` if you want to branch without mutating the original transcript).
4. **Lines 20 and 21 (`"defaultMode": "bypassPermissions"` and repo `allow` rules on an untrusted workspace):** Claude Code ignores `"auto"` and `"bypassPermissions"` inside repository `.claude/settings.json` and `.claude/settings.local.json` to prevent repository self-escalation, and repository `allow` rules are ignored on untrusted `CI` folders until trusted. Pass `--permission-mode dontAsk` and `--allowedTools "Read,Grep,Glob,Bash(python -m unittest *)"` on the CLI (or configure them in user or managed policy).
5. **Line 35 (`raise SystemExit(1)` in `.claude/hooks/block_push.py`):** Exit code `1` signals a non-blocking hook error, allowing `git push --force` to proceed. Change line 35 to `raise SystemExit(2)` while keeping the message on `stderr` so Claude Code blocks the `Bash` call deterministically.

</details>

#### Drill B — Dense-Prose Option-Diff Elimination

Read the left-pane specification carefully, then compare all four three-sentence options (`A` through `D`) to find the single option that satisfies every binding constraint.

> **Left-Pane Scenario:** A platform team maintains a large Python FastAPI and TypeScript React monorepo across multiple squads. First, Python and TypeScript style conventions must load automatically only when engineers read or edit matching files, without bloating unrelated sessions in root `./CLAUDE.md`. Second, an architecture discovery workflow runs dozens of noisy `grep` and file-read steps whose intermediate trace must remain isolated from the parent conversation. Third, corporate security enforces a non-overridable ban on `Bash(curl * | bash)` via Enterprise Managed Policy (`managed-settings.json`), and a repository `PreToolUse` hook must deterministically block `git push --force`. Fourth, an unattended GitHub Actions PR review runs in a clean container on a shared runner pool with an untrusted repository checkout, relies on a team plugin declared in `.claude/settings.json` (`enabledPlugins`), and runs a follow-up verification step against that exact PR session.

Which configuration and workflow design satisfies **all** requirements?

- **A.** Place Python and TypeScript standards in `.claude/rules/*.md` with `paths:` globs so they load only on matching files, and run the discovery `SKILL.md` with `context: fork` to isolate noisy search output from the parent session. Keep security `deny` rules in Enterprise `managed-settings.json` while allowing developers to relax them per machine via `.claude/settings.local.json`, and enforce forbidden shell checks using a `PreToolUse` hook that exits with code `1` on violation. Execute the unattended GitHub Actions review using `"defaultMode": "bypassPermissions"` in `.claude/settings.json`, `--output-format stream-json` without `--verbose`, and `--continue` for the follow-up step.
- **B.** Place Python and TypeScript standards in `.claude/rules/*.md` with `paths:` globs so they load only on matching files, and run the discovery `SKILL.md` with `context: fork` to isolate noisy search output from the parent session. Keep non-overridable security `deny` rules in Enterprise `managed-settings.json` (which no repository, local, or CLI layer can weaken), and enforce forbidden shell checks deterministically using a `PreToolUse` hook that writes to `stderr` and exits with code `2`. Install required team plugins with `claude plugin install` on the fresh runner, execute `claude -p` (without `--bare`) using `--permission-mode dontAsk`, `--allowedTools`, and `--output-format json`, and pass `--resume "$SESSION_ID"` for the follow-up step.
- **C.** Place Python and TypeScript standards in `.claude/rules/*.md` without `paths:` globs so every session receives full cross-stack context, and run the discovery `SKILL.md` without `context: fork` so its intermediate search output remains in the parent session. Keep non-overridable security `deny` rules in Enterprise `managed-settings.json`, and rely on `./CLAUDE.md` prose instructions instead of a `PreToolUse` hook so `@filename` references and `Bash` calls share one uniform policy path. Install required team plugins with `claude plugin install` on the fresh runner, execute `claude -p` with `--bare` and `--permission-mode dontAsk`, and pass `--resume "$SESSION_ID"` for the follow-up step.
- **D.** Place Python and TypeScript standards in `.claude/rules/*.md` with `paths:` globs so they load only on matching files, and run the discovery `SKILL.md` with `context: fork` to isolate noisy search output from the parent session. Keep non-overridable security `deny` rules in Enterprise `managed-settings.json`, and enforce forbidden shell checks deterministically using a `PreToolUse` hook that writes to `stderr` and exits with code `2`. Skip `claude plugin install` because `enabledPlugins` is declared in `.claude/settings.json`, execute `claude -p` using `--permission-mode dontAsk` without `--allowedTools` (relying on repository `allow` rules in the untrusted workspace), and pass `--continue` for the follow-up step.

<details>
<summary>Reveal Mechanism-Diff Walkthrough & Option Rationales</summary>

| Option | Operative Mechanism & Precedence | Violated Binding Constraint |
|---|---|---|
| **A** | `paths:` rules and `context: fork` (valid); `settings.local.json` weakening `managed-settings.json`, hook exit `1`, repo `bypassPermissions`, `stream-json` without `--verbose`, `--continue` | Fails Enterprise `deny` precedence, deterministic hook blocking (exit `2`), repo `bypassPermissions` security boundary, `stream-json --verbose`, and shared-CI session isolation |
| **B** | `paths:` rules, `context: fork`, top-tier `managed-settings.json` `deny`, `PreToolUse` `stderr` with exit `2`, `claude plugin install` without `--bare`, `dontAsk` with `--allowedTools`, `--output-format json`, `--resume "$SESSION_ID"` | None — satisfies every monorepo, isolation, precedence, hook, and unattended `CI` constraint |
| **C** | Unfiltered rules, un-forked `SKILL.md`, `CLAUDE.md` prose instead of `PreToolUse` hook, `--bare` in `CI` | Bloats unrelated sessions and parent context, lacks deterministic `PreToolUse` enforcement, and disables installed plugins via `--bare` |
| **D** | `paths:` rules, `context: fork`, `managed-settings.json` `deny`, `PreToolUse` exit `2` (all valid in sentences 1 and 2); skips `claude plugin install`, omits `--allowedTools`, uses `--continue` | Fails clean-container plugin installation, untrusted-folder `dontAsk` allowlisting, and shared-runner session targeting |

- **Correct Answer:** **`B`**
- **Domain & Main Topic:** `D3` — `Claude Code` / `Claude Code Operation` and `Claude Code Customization and Extension`
- **Why Correct:** Option `B` uses `.claude/rules/*.md` with `paths:` globs to load stack conventions only for matching files, isolates noisy discovery work via `context: fork`, respects `managed-settings.json` as non-overridable tier 1 precedence, blocks `git push --force` deterministically with exit code `2` on `PreToolUse`, provisions plugins on the clean container with `claude plugin install` (while omitting `--bare`), enforces least privilege on the untrusted workspace with `--permission-mode dontAsk` and `--allowedTools`, and resumes the exact PR session with `--resume "$SESSION_ID"`.
- **Why Other Options Are Incorrect:**
  - **A:** Lower-tier `.claude/settings.local.json` cannot override an Enterprise `managed-settings.json` `deny` rule, exit code `1` does not block a `PreToolUse` tool call, `bypassPermissions` is ignored in repository `.claude/settings.json`, `stream-json` in `-p` mode requires `--verbose`, and `--continue` risks colliding across shared `CI` runners.
  - **C:** Omitting `paths:` and `context: fork` bloats unrelated sessions and pollutes the parent context, `./CLAUDE.md` prose is advisory rather than deterministic (and `@filename` does not route through `PreToolUse`), and `--bare` skips the very plugins and repository hooks the pipeline expects to run.
  - **D:** Although its first two sentences are sound, skipping `claude plugin install` leaves `enabledPlugins` absent on a clean container, omitting `--allowedTools` leaves `dontAsk` with no effective allow rules on an untrusted checkout, and `--continue` is unsafe on a shared runner pool.
- **When to Pick Which (Exam Hint):** When four long prose options share nearly identical first sentences, scan the final operational sentence for `CI` traps (`claude plugin install` vs. `--bare`, `--allowedTools` on untrusted folders with `dontAsk`, `--output-format stream-json --verbose`, and `--resume "$SESSION_ID"` vs. `--continue`), and verify that hooks return exit code `2` rather than `1`.

</details>

---

## 9. Active Recall, Flashcards & Teach-Back Prompts

🧠 **Active Recall Check:** Answer these **before** checking the answer key below.

1. **Flashcard 1:** List the five runtime layers of `settings.json` precedence (four persistent scopes plus CLI flags) from highest to lowest authority, and explain how `CLAUDE.md` resolution differs.
2. **Flashcard 2:** What exact exit code must a shell `PreToolUse` hook return in Claude Code to deterministically block a tool call, and where should it write the explanation?
3. **Scenario Prompt:** Your `CI` pipeline runs `claude -p "Review PR" --output-format stream-json` inside a shared corporate runner that has access to internal artifact registries. Two things are wrong with this setup—what are they, and how do you fix them?
4. **Teach-Back Prompt:** Explain in 2–3 plain sentences when to choose a `SKILL.md` Skill instead of putting instructions in root `./CLAUDE.md` or `.claude/rules/*.md`.
5. **Debug Prompt:** Two developers want to run independent Claude Code sessions simultaneously on different branches of the same local repository clone without overwriting each other's files. Which CLI flag solves this?

### Active Recall Answer Key

1. **Answer 1:** For `settings.json`, the 5 runtime layers are **1. Enterprise Managed Policy** (`managed-settings.json`, highest) > **2. CLI Session Flags** (`--settings`, `--permission-mode`) > **3. Local Project Overrides** (`.claude/settings.local.json`) > **4. Shared Project Config** (`.claude/settings.json`) > **5. User Global Config** (`~/.claude/settings.json`, lowest), with **`deny` always winning**. By contrast, `CLAUDE.md` uses **directory-walk concatenation** (broadest to narrowest, with subdirectory `CLAUDE.md` files loaded on demand and soft recency weighting) rather than hard programmatic override.
2. **Answer 2:** Return **exit code `2`** and write the rejection reason to **`stderr`**. Claude Code treats exit code `2` (unlike exit code `1`) as a deterministic block and feeds the `stderr` message back to Claude so it knows why the tool call was denied.
3. **Answer 3:** First, `stream-json` in `-p` mode requires **`--verbose`**. Second, an unattended `CI` job on a shared runner needs an explicit non-interactive permission mode. Pass **`--permission-mode dontAsk`** with an `allow` list in `.claude/settings.json` (`--allowedTools` or user/managed settings on untrusted `CI` checkouts) so it neither hangs prompting nor runs unrestricted.
4. **Answer 4:** `./CLAUDE.md` loads into every session unconditionally, and `.claude/rules/*.md` auto-loads whenever matching `paths:` files are touched. Use `SKILL.md` for multi-step, portable domain workflows (optionally with `scripts/` and `references/`, and `context: fork` when isolation is needed) so only lightweight metadata loads at startup and full instructions load on demand.
5. **Answer 5:** Pass **`--worktree` (`-w`)** when launching each session. This flag creates an isolated Git worktree for each parallel session so the two developers can edit and test separate branches without overwriting each other's files.

---

## 10. Mastery Checklist & Remediation

- [ ] ✅ **Surfaces & Precedence:** I can name all 5 surfaces (`CLI`, desktop, `IDE`, web, mobile). I know the 5 runtime layers for `settings.json` (4 persistent scopes plus CLI session flags: `Enterprise > CLI Flags > Local > Project > User`, where `deny` always wins). I can also explain how `CLAUDE.md` directory-walk concatenation differs. *(If missed, review [Section 3](#3-core-mental-model-five-surfaces-config-precedence--extension-layers).)*
- [ ] ✅ **Permission Modes:** I know all 6 permission modes (`default`, `acceptEdits`, `plan`, `auto`, `dontAsk`, `bypassPermissions`) and when `dontAsk` vs. `bypassPermissions` is safe. *(If missed, review [Section 4.1](#41-claude-code-operation-memory-hygiene-plan-mode-and-permission-modes).)*
- [ ] ✅ **Headless `CI` & Sessions:** I use `-p` with `--output-format json` or `stream-json --verbose`, `--allowedTools` vs. `--tools`, `/clear` vs. `/compact`, and `--worktree` for parallel branches. *(If missed, review [Section 4.1](#41-claude-code-operation-memory-hygiene-plan-mode-and-permission-modes) and [Section 5](#5-progressive-worked-examples-cli-json--python-312).)*
- [ ] ✅ **Extension Selection & Authoring:** I can choose and author a **Hook** (exit code `2`), **Skill** (`SKILL.md`, including `context: fork`), and **Rules** (`.claude/rules/*.md` with `paths:`). I can also configure a **Subagent** (`.claude/agents/*.md`), **Slash Command** (`.claude/commands/*.md` with `$ARGUMENTS`), `.mcp.json`, and **Plugin** (`.claude-plugin/plugin.json`). *(If missed, review [Section 4.2](#42-claude-code-customization-and-extension-hooks-rules-skills-subagents-and-plugins) and [Section 5](#5-progressive-worked-examples-cli-json--python-312).)*

> **Diagnostics, Reliable Approach & Exam Perspective:**
> - **Diagnostics:** Inspect [`AD06`](../Artifact-Diagnostics/Diagnostics.md), [`AD14`](../Artifact-Diagnostics/Diagnostics.md), and [`AD23`](../Artifact-Diagnostics/Diagnostics.md) for settings precedence, `ANTHROPIC_MODEL` overrides, `@filename` hook bypasses, clean CI plugin installs, and `url_missing_type`.
> - **Reliable Approach:** Separate advisory guidance (`CLAUDE.md`) from deterministic blocks (exit code `2` hooks, `settings.json` `deny` rules), use `--permission-mode dontAsk` in CI, assert `mcp_server_errors == []`, and use setup scripts for `claude.ai/code` personal prefs.
> - **Exam Perspective:** Practice `S10`, `S11`, `S24`, and `S25` in [Scenarios.md](../Scenario-Bank/Scenarios.md) plus Case Study 1 in [Mock-Exam-14](../Mock-Exams/Mock-Exam-14-Verbose-Reading-Pressure-Hard.md).

---

## 11. Sources & Version Notes

*Verified against `RESEARCH/SOURCE-LEDGER.md` and `Exam-Blueprint.md` (`CCDV-F v1.1`) on `2026-12-01`.*

- [CCDV-F Exam Blueprint](../Exam-Blueprint.md) — Domain 3 (`8%`, ~5 scored items) covering `Claude Code Operation` and `Claude Code Customization and Extension`.
- [Claude Code Official Documentation](https://code.claude.com/docs/en/) — Covers `settings.json` precedence (4 persistent scopes plus CLI session flags, `deny` wins), `CLAUDE.md` directory-walk concatenation, 6 permission modes, Hooks (exit code `2`), Skills (`SKILL.md`, `context: fork`, `disable-model-invocation: true`), Rules (`.claude/rules/`), Subagents (`.claude/agents/*.md`), Slash Commands (`$ARGUMENTS`), `--worktree`, `-p` headless mode (`--bare`, `--allowedTools`, `--tools`, `--json-schema`, `--resume`, `--from-pr`), and Plugins.
- [Model Context Protocol Specification (`2026-07-28`)](https://modelcontextprotocol.io/specification/2026-07-28) — Defines team `.mcp.json` formatting (`"type": "http"`, `${ENV_VAR}`).
- **Domain courses:** *Claude Code 101* ([Skilljar](https://anthropic-partners.skilljar.com/path/claude-developer/claude-code-101)), *Claude Code in Action* ([Claude Academy](https://academy.claude.com/courses/claude-code-in-action) · [Skilljar](https://anthropic-partners.skilljar.com/path/claude-developer/claude-code-in-action)), *Introduction to agent skills* ([Claude Academy](https://academy.claude.com/courses/introduction-to-agent-skills) · [Skilljar](https://anthropic-partners.skilljar.com/path/claude-developer/introduction-to-agent-skills)), *Introduction to subagents* ([Skilljar](https://anthropic-partners.skilljar.com/path/claude-developer/introduction-to-subagents)), *Choose between a cloud session and Remote Control for a long task* ([Claude Academy](https://academy.claude.com/tutorials/cloud-session-or-remote-control)), and partner-gated `CCDV-F` prep on [Anthropic Partner Academy](https://anthropic-partners.skilljar.com/).
- **Best practices:** Keep `./CLAUDE.md` lean, scope language conventions with `paths:` globs, and package multi-repo workflows as versioned Plugins.
