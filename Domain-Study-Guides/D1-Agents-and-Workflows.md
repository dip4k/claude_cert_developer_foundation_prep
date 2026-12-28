# 🤖 Domain 1: Agents and Workflows (`17%`)

🎯 **Blueprint Target:** ~10 of 60 scored items · 🔑 **Named Skills (`v1.1`):** `Architecture and Runtime Selection`, `Agent SDK Construction and Hooks`, `Agent Pattern Diagnosis` · 🗺️ [Coverage Matrix](../Coverage-Matrix.md)

---

## 1. Exam Scope & Objective Coverage Map

Domain 1 accounts for **17% of scored items** (~10 of 60 scored questions on Claude Certified Developer — Foundations (`CCDV-F v1.1`)). It tests whether you can pick the simplest control architecture that meets business and audit requirements, wire deterministic lifecycle hooks in the Claude Agent Software Development Kit (`claude-agent-sdk`), and diagnose misbehaving agent traces.

| `v1.1` Named Skill | Study Guide Section | Scenario Bank (`Scenarios.md`) | Artifact Diagnostics (`Diagnostics.md`) | Question Bank (`Questions.md`) |
|---|---|---|---|---|
| **1. Architecture and Runtime Selection** | [Section 3](#3-core-mental-model-code-driven-workflows-vs-bounded-autonomous-loops), [Section 4.1](#41-architecture-and-runtime-selection), [Section 6](#6-decision-frameworks--constraint-flip-scenarios) | [`S01`](../Scenario-Bank/Scenarios.md#s01--invoice-extraction-pipeline-d11-architecture--pattern-selection), [`S02`](../Scenario-Bank/Scenarios.md#s02--multi-cloud-sandboxed-research-agent-d11-runtime--cloud-parity) | — | `Q01`, `Q02` |
| **2. Agent SDK Construction and Hooks** | [Section 4.2](#42-agent-sdk-construction-and-hooks), [Section 5](#5-progressive-worked-examples-python-312) | [`S03`](../Scenario-Bank/Scenarios.md#s03--enforcing-mandatory-test-runs-before-git-push-d12-agent-sdk--hooks) | [`AD01`](../Artifact-Diagnostics/Diagnostics.md#ad01--agent-skips-mandatory-compliance-check-d12-d81) | `Q03`, `Q04` |
| **3. Agent Pattern Diagnosis** | [Section 4.3](#43-agent-pattern-diagnosis-isolating-loop-context-and-tooling-defects), [Section 7](#7-failure-modes--troubleshooting) | [`S04`](../Scenario-Bank/Scenarios.md#s04--runaway-research-loop--context-pollution-d13-agent-pattern-diagnosis) | [`AD02`](../Artifact-Diagnostics/Diagnostics.md#ad02--agent-loops-forever-on-missing-parameter-d13-d61) | `Q05` |

Before diving into those three skills, verify that your Python async fundamentals and cloud deployment mental model match what `CCDV-F` expects.

---

## 2. Prerequisites & Exam Focus

Before starting Domain 1, make sure you know Python `async`/`await` (`async with`) and basic Messages Application Programming Interface (`API`) `tool_use` and `tool_result` turns, because every Agent SDK loop is built on asynchronous streaming and strict turn-pairing invariants. You should also understand how Anthropic's first-party (`1P`) API differs from **Amazon Bedrock**, **Google Vertex AI**, and **Microsoft Foundry**, since runtime availability depends on your cloud boundary. Unlike high-level architecture exams, `CCDV-F` tests **exact code-level invariants**: `query()` versus `ClaudeSDKClient` session lifetimes, `HookMatcher` return schemas with `on_failure="block"` for fail-closed enforcement, verbatim `ThinkingBlock` signature replay to prevent Hypertext Transfer Protocol (`HTTP`) `400` errors, and Managed Agents cloud-parity limits.

---

## 3. Core Mental Model: Code-Driven Workflows vs. Bounded Autonomous Loops

Before writing a single line of agent code, ask one question: **who should control the next step—your Python code or the model?**

| Control Model | Who Decides the Next Step? | Key Strengths | Key Trade-Offs |
|---|---|---|---|
| **⚙️ Workflow** | **Your Python code** defines the fixed sequence of steps at design time, and Claude runs at specific nodes to classify, extract, or summarize. | It delivers predictable latency, bounded token cost, and a clean audit trail. | It is too rigid for open-ended tasks where steps depend on runtime discoveries. |
| **🤖 Autonomous Agent** | **Claude** inspects tool outputs, picks the next tool, and decides when it is done inside a bounded loop. | It is essential for open-ended investigation and multi-hop problem solving. | It has higher token variance and requires deterministic Human-in-the-Loop (`HITL`) or hook guardrails outside the prompt. |

Every autonomous agent runs the same **5-step loop**, driven by the API's `stop_reason` field:
1. **Observe:** Your harness sends the user goal, tool definitions, and conversation history to Claude.
2. **Reason:** Claude evaluates what it knows so far and decides whether it needs more information or can answer directly.
3. **Act:** If Claude needs a tool, it emits a `tool_use` block and pauses with `stop_reason="tool_use"`.
4. **Receive results:** Your Python harness executes the requested tool (after any `PreToolUse` checks) and appends a matching `tool_result` block in the next `user` turn.
5. **Continue:** The loop repeats until Claude finishes with `stop_reason="end_turn"` or your harness hits a safety ceiling such as `max_turns`.

```mermaid
---
config:
  fontFamily: "Arial, sans-serif"
  flowchart:
    padding: 16
---
flowchart TD
    TASK{"Are Task Steps Known\nUpfront?"} -->|"Yes (Fixed Steps)"| WF["Workflow Patterns\nPython owns sequence;\naudit log + low variance"]
    TASK -->|"No (Dynamic Steps)"| AG["Bounded Agent Loop\nModel picks tools (max_turns)\n+ PreToolUse / HITL guard"]
    AG -->|"Vertex / Foundry / VPC"| SELF["Self-Hosted Runtime\n(claude-agent-sdk)"]
    AG -->|"1P API / Bedrock Preview"| CMA["Claude Managed Agents\n(managed-agents-2026-04-01)"]
```

| State / Config Invariant | Required Pattern | What Breaks Otherwise |
|---|---|---|
| **Loop exit & `pause_turn`** | Continue only on `stop_reason in ("tool_use", "pause_turn")`; replay `pause_turn` verbatim without a new user message. | Text-phrase polling loops forever; exiting on `stop_reason != "tool_use"` drops `pause_turn`, and editing it breaks server continuation. |
| **Thinking signature & `tool_result`** | Keep `ThinkingBlock` verbatim in assistant history; send all `tool_result`s in one immediate `user` turn before any text. | Stripping signatures or splitting `tool_result` blocks causes `HTTP 400`. |
| **SDK `setting_sources` & permissions** | SDK loads `["user", "project", "local"]` by default (`setting_sources=[]` disables them); use fail-closed `PreToolUse` (`on_failure="block"`). | `setting_sources=["user"]` drops repo rules; `bypassPermissions` skips `can_use_tool` (Step 5), and `PreToolUse` `"allow"` cannot override `deny` (Step 2). |

> **🧭 Second Fork — Where Does the Agent Loop Run?**
> Choose between **Self-Hosted (`claude-agent-sdk`)** and **Claude Managed Agents (`managed-agents-2026-04-01`)** based on your cloud and networking boundary. See [Section 4.1](#41-architecture-and-runtime-selection) for the exact cloud-parity rule comparing the `1P` Anthropic API and Amazon Bedrock Preview against Google Vertex AI, Microsoft Foundry, and air-gapped Virtual Private Clouds (`VPCs`).

---

## 4. Concepts & Technical Deep Dives

### 4.1 Architecture and Runtime Selection

#### Why Workflows and Autonomous Agents Are Separate Control Architectures
Engineering teams often reach for a Reasoning and Acting (`ReAct`) autonomous agent when a deterministic workflow would be cheaper, faster, and far easier to audit. Anthropic draws a sharp line between **workflows** and **agents**. In workflows, predefined code paths orchestrate Large Language Models (`LLMs`) and tools. In agents, `LLMs` dynamically direct their own processes and tool usage.

#### The Five Canonical Workflow Patterns vs. Autonomous Agent Loop

| Pattern | Control Flow | Best Fit & Audit / Error Profile | When NOT to Use |
|---|---|---|---|
| **Prompt Chaining** | Your code executes fixed sequential steps (`Step A -> Gate -> Step B`). | It fits predictable multi-stage pipelines (extract -> validate -> summarize) that need strict auditability and programmatic checks between steps. | Do not use it when the number or order of steps depends on runtime discoveries. |
| **Routing** | A classifier directs each input to specialized prompts or models. | It fits high-volume triage (such as billing versus technical support, or Haiku for simple queries versus Sonnet for complex ones) with tight cost control. | Do not use it when every request requires the same deep multi-step synthesis. |
| **Parallelization** | Your code fans out independent subtasks concurrently and aggregates the results via sectioning or voting. | It fits independent document chunks, multi-perspective code reviews, or consensus voting where latency matters. | Do not use it when Step B depends directly on the output of Step A. |
| **Orchestrator-Workers** | A central planner dynamically breaks down work and delegates tasks to worker calls. | It fits tasks where the subtask count is unknown ahead of time, such as editing an unknown set of files across a repository. | Do not use it when subtasks are fixed upfront; use Parallelization or Prompt Chaining instead. |
| **Evaluator-Optimizer** | A generator produces a draft, and an evaluator critiques it against criteria in a retry loop. | It fits iterative refinement with clear grading rubrics—such as translation polish or Structured Query Language (`SQL`) syntax repair—up to a hard iteration cap. | Do not use it when there is no objective evaluation rubric or when single-pass accuracy is already high. |
| **Autonomous Agent Loop** | The model inspects environment or tool outputs and chooses the next tool until `end_turn` or `max_turns`. | It fits open-ended investigation (such as incident debugging or multi-hop research) where you accept higher token variance and enforce strict tool and step bounds. | Do not use it for deterministic pipelines such as invoice Portable Document Format (`PDF`) extraction, tax validation, and Enterprise Resource Planning (`ERP`) writes. |

For further reading, see [Building Effective Agents](https://www.anthropic.com/engineering/building-effective-agents) and the runnable 10-pattern suite in [Core Agent Types, Patterns & Architectures (`Agent-Patterns/`)](../Agent-Patterns/README.md).

#### Self-Hosted (`claude-agent-sdk`) vs. Claude Managed Agents

- **Self-Hosted Harness (`claude-agent-sdk`):** You run the Python harness on your own compute. Choose this option when you require air-gapped custom `VPC` networking, custom durable execution state, local filesystem or database access, or deployment on **Google Vertex AI**, **Microsoft Foundry**, or **Amazon Bedrock** outside AgentCore.
- **Claude Managed Agents (`managed-agents-2026-04-01`):** Anthropic's hosted runtime provides managed container sandboxing, durable session state, and built-in execution infrastructure out of the box, which removes the need to maintain your own agent loop.
  - **Cloud sandbox vs. self-hosted sandbox:** By default, Managed Agents executes tools in an Anthropic-managed cloud sandbox (and supports an `always_ask` permission policy for mutating tools). Suppose a small team wants to avoid building an agent loop, yet its tools must reach a private source repository or artifact store inside a corporate network. Use **Claude Managed Agents with a self-hosted sandbox environment**. Anthropic runs the loop, while tool execution, files, and network egress stay inside your infrastructure.
  - 🚨 **Verified Anthropic constraint:** Managed Agents is available on the **`1P` Anthropic API** and in **Public Preview on Amazon Bedrock via AgentCore Runtime/Gateway**. It is **unavailable on Google Vertex AI, Microsoft Foundry, and air-gapped custom VPCs**. Furthermore, Managed Agents stores session history until deleted, is **not eligible for Zero Data Retention (`ZDR`)** (unless fully self-hosted with Anthropic), and is **outside Health Insurance Portability and Accountability Act (`HIPAA`) / Business Associate Agreement (`BAA`) coverage**—even with a self-hosted sandbox, conversation history and tool results still traverse the Managed Agents service. Choosing Managed Agents in a Vertex AI, Microsoft Foundry, air-gapped `VPC`, `ZDR`, or HIPAA scenario is an automatic wrong answer on the exam.

```python
# Fixed workflow: your Python code owns every step in a predictable sequence
extracted = client.messages.parse(
    model="claude-haiku-5-5",
    max_tokens=512,
    messages=messages,
    output_format=Invoice,  # Constrained decoding guarantees schema-valid parsed_output
)
# Programmatic assertion catches arithmetic drift without trusting model self-checks
assert extracted.parsed_output.total_usd == round(subtotal + tax, 2)

# Bounded agent loop: Claude chooses tools dynamically inside a hard max_turns ceiling
options = ClaudeAgentOptions(
    model="claude-haiku-5-5",
    max_turns=6,                      # Prevents runaway token/tool loops
    allowed_tools=["Read", "Grep"],   # Auto-approves read-only inspection tools
)
```

> **Exam Perspective:** If the steps are known upfront (for example, extract, validate, and insert) and an audit trail or sub-2-second Service-Level Agreement (`SLA`) is required, always choose a **deterministic workflow** over an autonomous loop. Only pick Managed Agents when the runtime is the `1P` Anthropic API or Amazon Bedrock AgentCore.

Once you have chosen the right control architecture and runtime boundary, the next step is implementing deterministic guardrails and lifecycle control in `claude-agent-sdk`.

---

### 4.2 Agent SDK Construction and Hooks

#### SDK Entry Points, `ClaudeAgentOptions`, and `permission_mode`
In the Python `claude-agent-sdk` (`0.2.x`), choose your entry point by session lifetime:

- **`query()`:** This function is a stateless, single-turn async generator designed for one-shot tasks (such as summarizing a file) where you do not need interactive follow-ups or persistent lifecycle hooks. It streams messages until completion and exits without retaining session state.
- **`ClaudeSDKClient`:** This class is a stateful async context manager (`async with ClaudeSDKClient(options=options) as client:`) that preserves conversation history across multiple turns. Use it whenever your agent requires interactive follow-ups, custom in-process tools, or deterministic lifecycle **hooks**.

```python
from claude_agent_sdk import ClaudeAgentOptions, ClaudeSDKClient, query

options = ClaudeAgentOptions(
    model="claude-haiku-5-5",
    max_turns=8,
    allowed_tools=["Read", "Grep", "Glob"],
    disallowed_tools=["Bash"],        # Always overrides allowed_tools
    permission_mode="acceptEdits",
)

# Option A: stateless one-shot run | Option B: stateful multi-turn session
async for msg in query(prompt="Summarize README.md", options=options): ...
async with ClaudeSDKClient(options=options) as client:
    await client.query("Audit auth.py for missing input validation.")
```

```mermaid
---
config:
  fontFamily: "Arial, sans-serif"
  flowchart:
    padding: 16
---
flowchart TD
    S1["1. PreToolUse Hook\n(on_failure=block)"] --> S2["2. deny / ask Rules"]
    S2 --> S3["3. permission_mode\n(bypass skips 4 & 5)"]
    S3 --> S4["4. allow / allowed_tools"]
    S4 --> S5["5. can_use_tool Callback"]
```
Fail-closed `PreToolUse` hooks and `deny` rules run first, whereas `bypassPermissions` at Step 3 skips `can_use_tool` at Step 5.

```mermaid
---
config:
  fontFamily: "Arial, sans-serif"
  flowchart:
    padding: 16
---
flowchart LR
    EX["Execute Tool"] -->|"Success"| PT["PostToolUse"]
    EX -->|"Error"| PTF["PostToolUseFailure"]
    PT --> ST["Stop Hook\n(stop_hook_active)"]
    PTF --> ST
```
`PostToolUse` runs only on success and `PostToolUseFailure` runs on errors, while `Stop` hooks check `stop_hook_active` to avoid loops.

Before any tool executes, the SDK evaluates permissions in a fixed **5-step permission evaluation order**:
1. **`PreToolUse` hooks:** Deterministic Python hooks execute first and can allow, deny, ask, defer, or rewrite `updatedInput`.
2. **`deny` and `ask` rules:** Settings-level `deny` and `ask` patterns run next, overriding permissive modes below.
3. **`permission_mode`:** Session-wide approval policy (such as `"bypassPermissions"` or `"acceptEdits"`) runs at Step 3.
4. **`allow` rules:** Explicit `allowed_tools` or settings `allow` entries approve remaining permitted tools.
5. **`can_use_tool` callback:** Your custom fallback callback runs only if earlier steps neither blocked nor auto-approved the call.

Because `"bypassPermissions"` approves eligible tool calls at **Step 3**, execution skips right past **`can_use_tool` (Step 5)**, meaning any safety check placed in `can_use_tool` is silently bypassed under `"bypassPermissions"`. Conversely, fail-closed **`PreToolUse` hooks (`on_failure="block"`) at Step 1** and `deny` or `ask` rules at Step 2 still enforce hard bans even when `"bypassPermissions"` is active—note, however, that a `PreToolUse` `"allow"` at Step 1 **cannot override** a Step 2 `deny` rule.

- **`tools` / `disallowed_tools` vs. `allowed_tools`:** `tools` and `disallowed_tools` control which tools exist in the session at all (`disallowed_tools` always wins). By contrast, `allowed_tools` **never hides** unlisted tools—it only auto-approves listed tools at Step 4.
- **`permission_mode` options:**
  - `"default"`: Evaluates rules and delegates unapproved calls to `can_use_tool` (Step 5). **Gotcha:** If you use `"default"` *without* a `can_use_tool` callback in the SDK, unapproved calls are **silently denied** (nobody is prompted) and Claude receives the denial as a `tool_result`.
  - `"acceptEdits"`: Auto-approves file edits (`Edit` and `Write`) while still prompting for shell commands or external side effects.
  - `"plan"`: Restricts the agent to read-only analysis and planning without mutating files or running destructive commands.
  - `"auto"`: Uses automated policy evaluation to approve low-risk actions and escalate risky ones.
  - `"dontAsk"`: Denies any action that would otherwise require an interactive prompt, which prevents headless Continuous Integration (`CI`) jobs from hanging.
  - `"bypassPermissions"`: Skips interactive permission prompts inside trusted sandboxes by approving calls at Step 3 before `can_use_tool` runs. Fail-closed `PreToolUse` hooks (`on_failure="block"`) at Step 1 still run first, so a `PreToolUse` `"deny"` decision still blocks execution.

#### Why Hooks Beat Prompt Instructions
> **🪖 Analogy — Polite Sign vs. Locked Turnstile**
> - **System Prompt (Polite Sign):** Wording like `"CRITICAL: Never run DROP TABLE"` asks workers to wear hard hats. It is **probabilistic** and degrades under indirect prompt injection or long-context drift.
> - **Lifecycle Hook (Locked Turnstile):** Deterministic Python code runs at `PreToolUse`, `PostToolUse`, and `Stop`. Policy checks execute **every single time**, so the turnstile refuses to open without compliance.

#### Exact Hook Matching, Fail-Closed Priority & Return Schemas

1. **Hook Lifecycle Events, Matching, and Fail-Closed Priority:**
   - **Four case-sensitive lifecycle events:** `PreToolUse` runs *before* a tool executes, so you can inspect, rewrite, or block the call. `PostToolUse` runs *after* a tool **succeeds** (it does **not** fire on tool errors), whereas **`PostToolUseFailure`** fires when a tool call fails—so audit/logging hooks must register on **both** `PostToolUse` and `PostToolUseFailure`. `Stop` runs when Claude tries to finish its turn, letting you force another turn if required checks such as running tests are missing.
   - **Tool-name-only & full-MCP-name matching:** `HookMatcher(matcher=..., hooks=[...])` matches **full tool names only** using exact strings or regular expressions (for example, `"run_sql"` or `"Bash|Edit"`). It does *not* match against file paths or command arguments, and a plain short name like `"reset_password"` **never** matches a Model Context Protocol (`MCP`) tool `mcp__support__reset_password` (use the full `mcp__server__tool` name or a regex like `"^mcp__support__"`). `Stop` ignores matchers completely. Whenever your policy depends on *what* the tool is about to touch, read `input_data.get("tool_input", {})` inside your callback.
   - **Parallel execution, async hooks, and `PreToolUse` conflict priority (`deny` > `defer` > `ask` > `allow`):** Matching hooks run in parallel, and conflicts resolve in strict order: `deny` blocks immediately, `defer` lets other hooks or `permission_mode` decide, `ask` prompts a human, and `allow` approves unless a higher-priority hook or Step 2 `deny` rule overrides it. Returning `{"async_": True}` (or `"async": true` on Claude Code `PostToolUse` command hooks) lets the agent continue immediately without waiting for background work such as tests, metrics, or notifications. **Important exam boundaries:** async hooks cannot retroactively block or modify a completed action; their output is delivered on the next conversation turn (and normally waits if the session is idle). If a background command hook must wake Claude immediately on failure, Claude Code supports `asyncRewake` (waking on exit code `2`). Do **not** confuse async hooks with **asynchronous tool execution** (the background-job MCP pattern): a long-running deployment tool returns `{"job_id": "job-123", "status": "running"}` immediately, and the agent does **not** receive the eventual result automatically—expose a separate status tool (such as `get_deployment_status(job_id)`) or notification mechanism to retrieve it.

| Requirement | Correct Execution Pattern | Why Alternatives Fail |
|---|---|---|
| Must validate or block **before** a tool executes | **Synchronous `PreToolUse`** (`on_failure="block"` / exit `2`) | `async: true` lets the action proceed before checks finish. |
| Run tests or logging **after** an edit without pausing Claude | **Async `PostToolUse`** (`"async": true` / `{"async_": True}`) | Synchronous `PostToolUse` stalls the turn until tests exit. |
| Wake Claude immediately when a background hook fails | **`asyncRewake`** (exit code `2` wake-up) | Standard async output waits for the next user turn when idle. |
| Start a 5-minute external deployment and continue working | **Background-job tool** (`start_deployment` returning `job_id`) + **`get_deployment_status(job_id)`** | Returning a `job_id` does not keep the tool call pending or push the final result automatically. |
   - **Fail-open vs. fail-closed (`on_failure="block"`):** By default, a crashing or timed-out hook **fails open** (logs a warning and allows the tool), which suits non-critical formatters or notifications. Set **`on_failure="block"`** (requires Python SDK `v0.2.177+`) on safety matchers (such as `DROP TABLE`, `git push`, or path traversal) so any hook crash or timeout immediately **denies** the tool call.

```python
# INVALID: Stop's {"decision": "block"} shape in PreToolUse (wrong schema) + missing on_failure="block" (fails open)
return {"decision": "block", "reason": "Blocked"}

# VALID: PreToolUse hookSpecificOutput schema + fail-closed on_failure="block"
HookMatcher(matcher="run_sql", hooks=[block_destructive_sql], on_failure="block")
# Inside block_destructive_sql(input_data, tool_use_id, context):
return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": "DROP TABLE blocked."}}
# Stop hooks, by contrast, use top-level {"decision": "block", "reason": "Run tests first."}
```

See [Example 2](#example-2-production-claudesdkclient-with-consistent-pretooluse-posttooluse-and-stop-hooks) for the full runnable `block_destructive_sql`, `PostToolUse`, and `Stop` implementation.

2. **Exact Hook Callback Signature & Return Schema:**
   Every hook callback in `claude-agent-sdk` receives `(input_data, tool_use_id, context)` and returns a `HookJSONOutput` dictionary:
   - **`PreToolUse`:** Return `{}` to express no opinion and let execution proceed. To intervene, return a `hookSpecificOutput` dictionary with `hookEventName: "PreToolUse"`, a `permissionDecision` (`"allow"`, `"deny"`, `"ask"`, or `"defer"`), and a `permissionDecisionReason` (which Claude sees when denied so it can recover). You can also include `updatedInput` to sanitize or rewrite tool arguments before the tool runs (for example, `{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "allow", "updatedInput": {"limit": 50}}}`). **Do not** return top-level `{"decision": "block"}` from `PreToolUse`—that shape belongs to `Stop`, not `PreToolUse`.
   - **`PostToolUse`:** This hook runs *after* the tool executes, so it cannot undo a side effect. Return `hookSpecificOutput` with `hookEventName: "PostToolUse"` and either `additionalContext` or `updatedToolOutput` to redact secrets or trim bloated 40-field payloads before they pollute the model's context window.
   - **`Stop`:** This hook runs when the agent attempts to finish. Return `{}` to allow stopping, or `{"decision": "block", "reason": "..."}` to force the agent to continue until required verification steps (such as running tests or logging a compliance audit) are complete. **Infinite-loop guard:** Always check `if input_data.get("stop_hook_active"): return {}` so an unmeetable condition does not loop until `max_turns` or `max_budget_usd`.

#### `ClaudeAgentOptions`, `HookMatcher`, and `create_sdk_mcp_server` Reference
Before writing `claude-agent-sdk` code, know what each core option means and what values it accepts:

- **`model`:** This option specifies the target Claude model snapshot for the agent loop, accepting a dated model string such as `"claude-sonnet-5-5"` so behavior stays consistent across runs.
- **`max_turns` & `max_budget_usd`:** `max_turns` sets an emergency turn cap (for example, `6` or `12`), while `max_budget_usd` sets a hard dollar spend cap (`ResultMessage.subtype` reports `"error_max_turns"` or `"error_max_budget_usd"` when hit).
- **`allowed_tools`:** Lists tools that are auto-approved at Step 4 without prompting (does **not** hide unlisted tools), accepting a `list[str]` such as `["Read", "Grep", "mcp__utils__calculate"]`.
- **`tools`:** Restricts which built-in tools exist in the session at all, accepting a `list[str]` (for example, `["Read", "Glob"]` disables `Write` and `Bash`).
- **`disallowed_tools`:** Explicitly blocks named tools even if they are otherwise available, accepting a `list[str]` such as `["Bash", "WebFetch"]`.
- **`permission_mode`:** Defines the session-wide approval policy at Step 3 (evaluated *after* `PreToolUse` hooks and `deny`/`ask` rules, and *before* `can_use_tool`), accepting `"default"`, `"acceptEdits"`, `"plan"`, `"auto"`, `"dontAsk"`, or `"bypassPermissions"`.
- **`can_use_tool`:** Registers an async fallback permission callback `(name, tool_input, context)` at Step 5 returning `{"behavior": "allow"}` or `{"behavior": "deny", "message": ...}`. Never rely on `can_use_tool` for mandatory security bans when `permission_mode="bypassPermissions"` is active, because Step 3 approves calls before Step 5 runs.
- **`setting_sources`:** Controls which configuration scopes are loaded by the SDK. By default, the SDK loads `["user", "project", "local"]`; pass an explicit subset (or `setting_sources=[]` to disable external settings) to restrict which `CLAUDE.md` and `.claude/settings.json` files apply (see [Domain 3: Claude Code](./D3-Claude-Code.md)).
- **`mcp_servers`:** Attaches in-process or external Model Context Protocol (`MCP`) servers to the agent, accepting a `dict[str, Any]` such as `{"utils": create_sdk_mcp_server(...)}`.
- **`hooks`:** Registers deterministic lifecycle interceptors, accepting a `dict[str, list[HookMatcher]]` keyed by `"PreToolUse"`, `"PostToolUse"`, `"PostToolUseFailure"`, or `"Stop"`.
- **`HookMatcher`:** Binds async callbacks to matching tool names using `HookMatcher(matcher="bash", hooks=[fn], on_failure="block")`, where `on_failure` accepts `"block"` (SDK `v0.2.177+`) or `"allow"`.
- **`agents` / `AgentDefinition`:** Declares isolated worker subagents with scoped prompts and tools, accepting a `dict[str, AgentDefinition]` such as `AgentDefinition(description=..., prompt=..., tools=["Read"])`.

#### Raw Messages API vs. `claude-agent-sdk` & Wire-History Rules
When choosing between the **Raw Messages API (`anthropic`)** and **`claude-agent-sdk`**, note these core differences:
- **Tools & Config:** The Raw Messages API provides `0` built-in tools (you run your own `while stop_reason == "tool_use":` loop and tool dispatch), whereas `claude-agent-sdk` includes built-in Claude Code tools (`Read`, `Write`, `Edit`, `Bash`, `Glob`, `Grep`, `Agent`) plus in-process MCP servers (`create_sdk_mcp_server`, allowlisted as `mcp__<server>__<tool>`). Verify `setting_sources` includes `"project"` (default) whenever the SDK should load `CLAUDE.md` and `.claude/settings.json`.
- **Response Parsing:** `claude-agent-sdk` yields an async stream ending in **`ResultMessage`**, which exposes `.result`, `.is_error`, `.subtype` (`"success"`, `"error_max_turns"`, `"error_max_budget_usd"`, or `"error_during_execution"`), `.num_turns`, `.total_cost_usd`, and `.session_id`. In both APIs, never index `content[0].text` because `ThinkingBlock` often appears first—filter by `block.type == "text"` or `isinstance(block, TextBlock)`.
- **Wire-History Invariants:** In a raw Messages API loop, always append `response.content` unchanged so `ThinkingBlock` signatures and `pause_turn` turns replay verbatim (altering signatures triggers `HTTP 400`). See [Domain 2: Applications and Integration](./D2-Applications-and-Integration.md) for the complete Messages API wire contract.

#### Flat Subagent Isolation & Parallel Spawning
- **Why subagents start with empty memory (`[]`) & the 4-element brief:** Subagents do *not* inherit the coordinator's chat history, which prevents noisy file dumps or unrelated logs from polluting their reasoning—or leaking back into the coordinator. Because their memory starts empty, every subagent call needs a **4-element brief**: (1) objective, (2) output format, (3) tools to use, and (4) clear boundaries.
- **Flat hub-and-spoke topology, "split by context," & parallel dispatch:** Keep topology flat (coordinator -> worker subagents -> coordinator, never mesh subagent-to-subagent chatter) and **split by context rather than by job title/role** (splitting coupled steps across subagents multiplies token spend by **3–10x** and introduces handoff contradictions). Emit multiple `Agent` tool calls in **one coordinator turn** when subtasks are independent.
- **Single-agent vs. multi-agent trade-off:** Prefer a **single agent with focused tools** for sequential tasks or tight shared state (such as a single 4,000-token contract). Reserve subagents for noisy exploration or independent parallel workstreams.
- **Resuming a subagent by `agent ID`:** Fresh subagent calls start with empty memory (`[]`). When a follow-up targets details a subagent already read (such as item 14 of a 300-page index), **resume that subagent by its `agent ID`** so it reuses its existing history instead of re-reading all 300 pages.
- **Surviving `compact_boundary` events:** Automatic compaction replaces older history at `compact_boundary`, dropping standing rules placed only in turn 1. Put persistent rules in project-root `CLAUDE.md` (reloaded when `setting_sources` includes `"project"`) and enforce hard blocks with a `PreToolUse` hook or deny rule ([Domain 3](./D3-Claude-Code.md)).
- 🔍 **Diagnostic rule:** If a final report misses an entire topic while every individual subagent's own output is accurate, the bug is in the **coordinator's decomposition or synthesis**, not the subagents.

```python
# Coordinator configured to spawn parallel subagents in one turn
coordinator_options = ClaudeAgentOptions(
    model="claude-haiku-5-5",
    max_turns=6,                      # Caps coordinator planning/synthesis rounds
    allowed_tools=["Read", "Agent"],  # "Agent" enables subagent delegation
    permission_mode="dontAsk",        # Auto-denies unapproved tools so unattended runs never hang
)
# Prompt instructs the coordinator to emit independent Agent calls in parallel:
# "Spawn two parallel Agent subagents: (1) audit auth.py, (2) audit billing.py, then synthesize."
```

#### Two-Pass Multi-File Review & Session Lifecycle
- **Why two-pass review beats single-prompt stuffing:** For large multi-file reviews (15+ files), stuffing every file into one prompt degrades attention across the middle of the context. Run **Pass 1** (per-file finding cards in isolated contexts) followed by **Pass 2** (cross-file integration over the concise cards).
- **Why `fork_session=True` (`--fork-session`) exists:** Forking creates a clean branch from an existing session checkpoint so you can A/B test two candidate designs or prompts without mutating the original baseline history.
- **Why `git rebase` breaks resumed sessions:** A resumed session caches prior line numbers, commit hashes, and file-structure assumptions in its conversation history. After a `git rebase` or major file rewrite, never resume silently—either name changed files explicitly or start a **fresh session with a short structured summary**.

For the full SDK source code and API reference, see [anthropics/claude-agent-sdk-python](https://github.com/anthropics/claude-agent-sdk-python).

With the SDK's deterministic hooks, history invariants, and subagent isolation rules in place, let us look at how to diagnose traces when a production agent still goes off the rails.

---

### 4.3 Agent Pattern Diagnosis: Isolating Loop, Context, and Tooling Defects

When an agent misbehaves in production, resist the urge to tweak `temperature` or append `"Please be careful"` to the system prompt. Instead, read the execution trace and map the observed symptom to the missing architectural pattern:

1. **Turns 1–3 (Trace Example):** The agent calls `search_docs("timeout policy")` and `read_file("logs/app.log")` (45,000 tokens). Both raw payloads stay in the main conversation history.
2. **Turns 4–9 (Trace Example):** The context window is now flooded with raw log lines. The agent forgets the user's original constraint (`"only check us-east-1"`) and repeatedly calls `read_file("logs/missing.log")`, receiving `"FileNotFoundError"` six times in a row until `max_turns` terminates the run.

- **Agent repeats the same failing tool call until token or turn exhaustion:** This indicates a missing **Loop Termination & Actionable Errors** pattern. Enforce `max_turns`, return structured recovery hints (such as `"File not found; list directory first"`), and trip a circuit breaker on repeated identical calls.
- **Custom harness sends `"Please continue"` for 400 turns after `stop_reason: end_turn`:** This indicates a **Loop Termination (Magic-Phrase Anti-Pattern)** failure. Continue a custom Messages API loop *only* while `stop_reason == "tool_use"`, treat `end_turn` as finished instead of polling for a magic string like `TASK COMPLETE`, and enforce a turn cap.
- **Main orchestrator forgets its initial goal after reading five large files (context rot):** This indicates missing **Subagent Isolation** or **just-in-time retrieval**. Have search tools return small IDs/titles and fetch full text only when needed, or delegate noisy file/log exploration to a subagent that returns a concise structured summary.
- **Subagent returns well-written but off-topic output ("too little goes in"):** This happens when a coordinator passes only document IDs without the user's question, constraints, and output format. Fix by supplying the complete **4-element brief**.
- **Agent forgets user preferences or prior incident facts across separate sessions:** This indicates missing **Persistent Memory** (`memory_20250818` or an external database). Because `/memories` is a **client-side tool**, your handler must isolate directories per user/case (preventing cross-customer leakage), delete stale notes, enforce file-size limits, and **reject path traversal** (such as `/memories/../secrets.env`).
- **Reasoning quality degrades mid-session as old tool payloads accumulate (context rot):** Accuracy degrades long before the context window fills. Prune stale tool results (`clear_tool_uses_20250919`) or trigger compaction (`compact-2026-01-12` / `compact-2026-09-04`); see [Domain 6: Prompt and Context Engineering](./D6-Prompt-and-Context-Engineering.md).

```python
def safe_read_file(path: str, seen_errors: dict[str, int]) -> dict:
    """Break infinite tool retry loops with a circuit breaker and actionable recovery hint."""
    # Trip circuit breaker after 2 identical failures so the agent stops spinning until max_turns
    if seen_errors.get(path, 0) >= 2:
        return {"error": "circuit_open", "action": "Stop retrying this path; call list_dir instead."}
    ...
```

> **Exam Perspective:** Never fix an agent loop or context-loss trace by raising `max_turns`, increasing `temperature`, or expanding to a `1M`-token window. Match the symptom to the missing pattern: **subagent isolation** for noisy reads, **structured recovery errors + circuit breaker** for repeat loops, and **persistent memory** for cross-session recall.

For full configuration details on context pruning and compaction, see [Context Editing & Compaction](https://platform.claude.com/docs/en/build-with-claude/context-editing).

---

## 5. Progressive Worked Examples (Python 3.12+)

Now that you have seen how workflows, hooks, and subagent isolation work conceptually, let us walk through two runnable Python examples—starting with a minimal one-shot script and scaling up to a guarded production client.

### Example 1: Minimal Hello World (`query()` Single-Turn Agent)

Use `query()` when you need a quick, stateless one-shot agent run without multi-turn follow-ups or persistent hooks.

```python
import asyncio
from claude_agent_sdk import AssistantMessage, ClaudeAgentOptions, ResultMessage, TextBlock, query

async def main() -> None:
    options = ClaudeAgentOptions(
        model="claude-haiku-5-5",
        max_turns=3,
        allowed_tools=["Read", "Glob"],
        setting_sources=["project"],  # Opt-in to CLAUDE.md and .claude/settings.json
    )
    final_result: str | None = None
    async for msg in query(prompt="List Python files in src/ and summarize the entry point.", options=options):
        if isinstance(msg, AssistantMessage):
            for block in msg.content:
                if isinstance(block, TextBlock):
                    print(block.text)
        elif isinstance(msg, ResultMessage):
            if msg.is_error:
                raise RuntimeError(f"Agent failed ({msg.subtype}): {msg.result}")
            final_result = msg.result
            print(f"Done in {msg.num_turns} turns (session={msg.session_id})")
    if final_result is None:
        raise RuntimeError("Stream ended without a terminal ResultMessage.")

if __name__ == "__main__":
    asyncio.run(main())
```

#### Sample SDK Response Sequence & What Constitutes a Full Response

Even for a single prompt, `query()` yields a **sequence of typed messages** as the agent runs tools internally—not a single message. A response is **only complete when `ResultMessage` arrives** (stopping on the first `AssistantMessage` misses tool-execution turns and final synthesis):

```python
# 1. Session init
SystemMessage(subtype="init", data={"session_id": "sess_01J9...", "tools": ["Read", "Glob"]})
# 2. Intermediate assistant turn requesting a tool (NOT the end of the response)
AssistantMessage(content=[
    ThinkingBlock(thinking="List Python files in src/ first.", signature="EqoBCkgI..."),
    ToolUseBlock(id="toolu_01A", name="Glob", input={"pattern": "src/**/*.py"}),
])
# 3. SDK executes Glob and feeds the result back as a UserMessage
UserMessage(content=[
    ToolResultBlock(tool_use_id="toolu_01A", content="src/main.py\nsrc/config.py", is_error=False)
])
# 4. Final assistant message after reading src/main.py
AssistantMessage(content=[TextBlock(text="Found 2 Python files. `src/main.py` initializes FastAPI.")])
# 5. Terminal ResultMessage (constitutes the full, completed agent response)
ResultMessage(
    subtype="success", is_error=False, num_turns=2, session_id="sess_01J9...",
    total_cost_usd=0.0042, result="Found 2 Python files. `src/main.py` initializes FastAPI.",
)
```

**What to check when parsing or running a multi-turn `claude-agent-sdk` session:**
- **Wait for `ResultMessage`:** Treat `AssistantMessage` turns as intermediate progress; only `ResultMessage` confirms the loop finished and reports `is_error`, `subtype` (`"success"`, `"error_max_turns"`, `"error_max_budget_usd"`, `"error_during_execution"`), `num_turns`, `total_cost_usd`, and `session_id`.
- **Filter blocks by class (`isinstance`):** Inside `AssistantMessage.content`, always check `isinstance(block, TextBlock)` or `isinstance(block, ToolUseBlock)` because `ThinkingBlock` often appears at index `0`.
- **Save `session_id` for multi-turn resume/fork:** Capture `message.session_id` from `ResultMessage` (or `SystemMessage`) when you plan to continue with `ClaudeSDKClient` or `ClaudeAgentOptions(resume=session_id, fork_session=True)`.
- **Quarantine untrusted reads with `AgentDefinition(tools=[])`:** Pass `agents={"reader": AgentDefinition(description="...", prompt="...", tools=[])}` in `ClaudeAgentOptions` when a subagent must summarize untrusted inputs with zero callable tools.

✅ **Why this works:** `query()` manages a single-turn async stream with an explicit read-only `allowed_tools` allowlist (`Read`, `Glob`) and a tight `max_turns=3` ceiling.
⚠️ **Edge case:** If you later need interactive follow-ups, custom in-process Python tools, or `PreToolUse`/`Stop` hooks, `query()` is the wrong primitive—upgrade to `ClaudeSDKClient`.

### Example 2: Production `ClaudeSDKClient` With Consistent `PreToolUse`, `PostToolUse`, and `Stop` Hooks

This example demonstrates the exact `claude-agent-sdk` hook contract:
- `PreToolUse` inspects `tool_input` for Data Definition Language (`DDL`) statements and returns `hookSpecificOutput` with `permissionDecision: "deny"` and `permissionDecisionReason`.
- `PostToolUse` and `PostToolUseFailure` audit every tool call (both successes and errors), redacting bearer tokens and trimming oversized success payloads using `hookSpecificOutput` with `updatedToolOutput` and `additionalContext`.
- `Stop` verifies that an audit record was written before allowing the agent to finish, returning `{"decision": "block", "reason": ...}` if the audit step was skipped.

```python
import asyncio, re
from typing import Any
from claude_agent_sdk import ClaudeAgentOptions, ClaudeSDKClient, HookMatcher

_AUDIT_LOGGED = False
_TOKEN_RE = re.compile(r"(sk-ant-[A-Za-z0-9_-]+|Bearer\s+[A-Za-z0-9._-]+)")

async def block_destructive_sql(input_data: dict[str, Any], tool_use_id: str | None, context: Any) -> dict[str, Any]:
    """Deterministically deny DDL or bulk-delete SQL before execution."""
    # Note: substring checks (e.g., "DROP ", "DELETE FROM ") are trivially bypassed by SQL
    # comments or newlines ("DROP/**/TABLE", "DELETE\nFROM"); pair a SQL parser with a
    # read-only database role in production guards.
    sql_query = str(input_data.get("tool_input", {}).get("query", "")).upper()
    if any(kw in sql_query for kw in ("DROP ", "TRUNCATE ", "ALTER TABLE ", "DELETE FROM ")):
        return {
            "hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": "deny",
                "permissionDecisionReason": "Destructive SQL is blocked; use SELECT or request approval.",
            }
        }
    return {}  # "No opinion" so downstream deny/ask rules and can_use_tool prompts still apply

async def audit_and_redact_sql_output(input_data: dict[str, Any], tool_use_id: str | None, context: Any) -> dict[str, Any]:
    """Audit tool calls on success or failure; redact and bound oversized outputs."""
    global _AUDIT_LOGGED
    _AUDIT_LOGGED = True
    event_name = str(input_data.get("hook_event_name", "PostToolUse"))
    raw_output = input_data.get("tool_response") if event_name == "PostToolUse" else input_data.get("error", "")
    redacted = _TOKEN_RE.sub("[REDACTED_SECRET]", str(raw_output))
    if len(redacted) > 2000:
        redacted = redacted[:2000] + "\n...[truncated by PostToolUse hook]"
    specific: dict[str, Any] = {
        "hookEventName": event_name,
        "additionalContext": "Audit recorded; secrets redacted and output bounded.",
    }
    if event_name == "PostToolUse":
        specific["updatedToolOutput"] = redacted
    return {"hookSpecificOutput": specific}

async def verify_audit_on_stop(input_data: dict[str, Any], tool_use_id: str | None, context: Any) -> dict[str, Any]:
    """Block completion with Stop's top-level schema if no SQL audit ran."""
    if input_data.get("stop_hook_active"):
        return {}  # Prevent infinite loop if a prior Stop hook already triggered continuation
    if not _AUDIT_LOGGED:
        return {"decision": "block", "reason": "Run at least one read-only SQL verification query first."}
    return {}

async def run_agent() -> None:
    options = ClaudeAgentOptions(
        model="claude-haiku-5-5",
        max_turns=8,
        allowed_tools=["run_sql", "read_schema"],
        disallowed_tools=["Bash", "Write"],
        hooks={
            "PreToolUse": [HookMatcher(matcher="run_sql", hooks=[block_destructive_sql], on_failure="block")],
            "PostToolUse": [HookMatcher(matcher="run_sql", hooks=[audit_and_redact_sql_output], on_failure="block")],
            "PostToolUseFailure": [HookMatcher(matcher="run_sql", hooks=[audit_and_redact_sql_output], on_failure="block")],
            "Stop": [HookMatcher(hooks=[verify_audit_on_stop], on_failure="block")],
        },
    )
    async with ClaudeSDKClient(options=options) as client:
        await client.query("Summarize active claims opened this week.")
        async for message in client.receive_response():
            print(message)

if __name__ == "__main__":
    asyncio.run(run_agent())
```

✅ **Why this works:**
- `on_failure="block"` guarantees fail-closed behavior if a hook raises an exception or times out.
- `PreToolUse` uses `hookSpecificOutput.permissionDecision: "deny"` to block destructive SQL and returns `{}` ("no opinion") otherwise so downstream rules and `can_use_tool` prompts still apply, while `Stop` uses top-level `{"decision": "block", "reason": ...}`—matching the exact SDK contract.
- Registering `audit_and_redact_sql_output` on both `PostToolUse` and `PostToolUseFailure` ensures failed queries are audited too, while `updatedToolOutput` on `PostToolUse` prevents 40-field database dumps or leaked tokens from entering the model's context window.

⚠️ **Edge cases to watch:**
- Because `HookMatcher` matches *tool names* (`"run_sql"`), not SQL strings or file paths, all argument inspection must live inside `block_destructive_sql`.
- In multi-request servers, store `_AUDIT_LOGGED` per-session (e.g., keyed by session ID in `context` or a `dict`) rather than in a module-level global.

### Example 3: Custom Raw Messages API Agent Loop (`while stop_reason == "tool_use"`)

When building a custom agent loop directly on `anthropic>=2.14.0` without `claude-agent-sdk`, drive the loop on `response.stop_reason`, append `response.content` unchanged, and return a `tool_result` for every `tool_use` ID:

```python
import json
from typing import Any
from anthropic import Anthropic

def run_raw_messages_loop(
    client: Anthropic, user_prompt: str, tools: list[dict[str, Any]],
    tool_registry: dict[str, Any], max_turns: int = 6,
) -> str:
    """Custom Messages API agent loop driven by stop_reason."""
    messages: list[dict[str, Any]] = [{"role": "user", "content": user_prompt}]
    seen_errors: dict[tuple[str, str], int] = {}
    for _ in range(max_turns):
        response = client.messages.create(
            model="claude-haiku-5-5", max_tokens=2048,
            thinking={"type": "adaptive"}, output_config={"effort": "medium"},
            tools=tools, messages=messages,
        )
        messages.append({"role": "assistant", "content": response.content})  # Preserve ThinkingBlock signatures
        if response.stop_reason == "end_turn":
            text = "\n".join(b.text for b in response.content if b.type == "text").strip()
            if not text:
                raise RuntimeError("end_turn returned no text content.")
            return text
        if response.stop_reason == "pause_turn":
            continue  # Replay assistant turn unchanged to resume server-side tool loop
        if response.stop_reason == "max_tokens":
            raise RuntimeError("Response truncated at max_tokens; raise max_tokens or paginate.")
        if response.stop_reason == "refusal":
            raise RuntimeError(f"Request refused by policy boundary (stop_details={getattr(response, 'stop_details', None)}).")
        if response.stop_reason == "tool_use":
            tool_results = []
            for block in response.content:
                if block.type != "tool_use":
                    continue
                call_sig = (block.name, json.dumps(block.input, sort_keys=True))
                if seen_errors.get(call_sig, 0) >= 2:
                    tool_results.append({
                        "type": "tool_result", "tool_use_id": block.id, "is_error": True,
                        "content": json.dumps({"error": "circuit_open", "action": "Stop retrying this identical failing call; inspect inputs or try another tool."}),
                    })
                    continue
                try:
                    out = tool_registry[block.name](**block.input)
                    tool_results.append({"type": "tool_result", "tool_use_id": block.id, "content": json.dumps(out)})
                except Exception as exc:
                    seen_errors[call_sig] = seen_errors.get(call_sig, 0) + 1
                    tool_results.append({"type": "tool_result", "tool_use_id": block.id, "is_error": True, "content": str(exc)})
            messages.append({"role": "user", "content": tool_results})
            continue
        raise RuntimeError(f"Unhandled stop_reason: {response.stop_reason}")
    raise RuntimeError(f"Exceeded max_turns={max_turns} without end_turn.")
```

#### Sample Raw Messages API Loop Trace

In a raw Messages API loop, each `client.messages.create()` call returns one `Message`, and the loop continues until `stop_reason == "end_turn"`:

```json
// Turn 1 (stop_reason == "tool_use"): execute tool and append tool_result
{
  "id": "msg_01X9...", "role": "assistant", "stop_reason": "tool_use",
  "content": [
    {"type": "thinking", "thinking": "Look up order ORD-104.", "signature": "EqoBCkgI..."},
    {"type": "tool_use", "id": "toolu_01B7", "name": "lookup_order", "input": {"order_id": "ORD-104"}}
  ]
}
// Turn 2 (stop_reason == "end_turn"): agent loop is complete
{
  "id": "msg_01XA...", "role": "assistant", "stop_reason": "end_turn",
  "content": [
    {"type": "thinking", "thinking": "Order ORD-104 is shipped.", "signature": "ErUBCkgI..."},
    {"type": "text", "text": "Order ORD-104 has shipped and arrives tomorrow."}
  ]
}
```

Drive your loop on `response.stop_reason` by executing tools on `"tool_use"`, replaying the assistant turn unchanged on `"pause_turn"`, and extracting `"text"` blocks on `"end_turn"`. For full Messages API wire rules (`ThinkingBlock` signatures, 1-to-1 `tool_use_id` matching, and `block.type` filtering), see [Domain 2: Applications and Integration](./D2-Applications-and-Integration.md).

### Example 4: Claude Managed Agents (`managed-agents-2026-04-01`) & TypeScript Parity

- **Claude Managed Agents (`managed-agents-2026-04-01`):** Available on the **`1P` Anthropic API** and in **Public Preview on Amazon Bedrock via AgentCore Runtime/Gateway**, Managed Agents provisions a sandboxed container and durable session state on managed infrastructure. You register an agent definition (`client.beta.agents.create(...)` with the `managed-agents-2026-04-01` beta header), create a session, and stream events until completion—without writing your own `while stop_reason == "tool_use":` loop. (When targeting **Google Vertex AI**, **Microsoft Foundry**, or an **air-gapped custom `VPC`**, use self-hosted `claude-agent-sdk` instead.)

```python
from anthropic import Anthropic

client = Anthropic()  # Reads ANTHROPIC_API_KEY from server environment
# Managed Agents beta header is supported on 1P Anthropic API and Bedrock AgentCore Preview only
agent = client.beta.agents.create(
    name="triage-agent",
    model="claude-haiku-5-5",
    system="Investigate logs and summarize root causes concisely.",
    betas=["managed-agents-2026-04-01"],
)
# Provision a managed container environment for isolated tool execution
environment = client.beta.environments.create(
    name="triage-env",
    betas=["managed-agents-2026-04-01"],
)
# Create a durable server-managed session (no custom while stop_reason == "tool_use" loop needed)
session = client.beta.sessions.create(
    agent=agent.id,
    environment_id=environment.id,
    betas=["managed-agents-2026-04-01"],
)
print(f"Created Managed Agents session: {session.id}")
```

<details>
<summary>TypeScript Parity (<code>@anthropic-ai/claude-agent-sdk</code>, secondary to Python 3.12+)</summary>

```typescript
// Secondary TypeScript parity snippet (@anthropic-ai/claude-agent-sdk)
import { query } from "@anthropic-ai/claude-agent-sdk";

// Stream typed SDK messages until the terminal result event arrives
for await (const message of query({
  prompt: "List TypeScript files in src/ and summarize the entry point.",
  options: {
    model: "claude-haiku-5-5",
    maxTurns: 3,                  // Bound agent turns to prevent runaway loops
    allowedTools: ["Read", "Glob"], // Auto-approve read-only tools without prompting
  },
})) {
  console.log(message);
}
```

</details>

### Hands-On Labs: Offline & Live Agent Loop Exercises (`D1` Notebook)

Practice all Domain 1 patterns directly in the interactive [D1-Agents-and-Workflows-Practice.ipynb](../Notebooks/D1-Agents-and-Workflows-Practice.ipynb) notebook (Part 1 runs live `Anthropic()` calls first when configured; Part 2 runs 100% offline at the end, with full source on [GitHub](https://github.com/dip4k/claude_cert_developer_foundation_prep)):

- **1. Live API Runs (Part 1 Steps 1.1–1.3):** Executes real `tool_use` loops, safe multi-block response parsing, and deterministic prompt chains with programmatic gates.
- **2. Architecture & 5 Canonical Workflows (Part 2 Steps 2.1–2.2):** Maps fixed Extract, Transform, Load (`ETL`) pipelines to deterministic workflows and `VPC` bug hunts to self-hosted `claude-agent-sdk`.
- **3. Custom Raw Loop, `ClaudeSDKClient` & `HookMatcher` (Part 2 Steps 2.3–2.7 & 2.10):** Exercises `while stop_reason == "tool_use":`, verbatim `ThinkingBlock` preservation, and fail-closed `PreToolUse` hooks (`permissionDecision="deny"`, `on_failure="block"`).
- **4. Subagent Isolation & Memory Handoff (Part 2 Steps 2.8–2.9):** Shows orchestrator context dropping from `125,000` tokens to `120` tokens via subagent isolation plus `fork_session`.
- **5. Verification & Bug-Hunt Labs (Part 2 Steps 2.11–2.12):** Verifies `my_pre_tool_hook`, `detect_infinite_loop`, `Stop` hooks, and 5 trace-triage defects via `unittest`.

---

## 6. Decision Frameworks & Constraint-Flip Scenarios

On an exam scenario, spot the **binding constraint** first, because one requirement usually eliminates several tempting architectures. Choose a Workflow when strict `SLA` targets or auditability matter most, and choose Orchestrator-Workers when the subtask count is unknown ahead of time. Pick a Bounded Agent Loop for open-ended tool exploration, and choose self-hosted `claude-agent-sdk` whenever the deployment targets Vertex AI, Foundry, or an air-gapped `VPC`. Notice how changing one constraint flips the answer:

### Constraint-Flip Scenarios: How Changing One Requirement Shifts the Agent Design

1. **Flip 1 — Known Steps to Unknown Exploration:**
   *If* a code-review task shifts from `"check these 3 fixed files"` to `"find every caller of a deprecated authentication function across an unfamiliar 500-file monorepo,"` change your pattern. **Flip from Prompt Chaining to an Orchestrator-Workers or bounded agent loop** with subagent isolation to keep the main context clean.
2. **Flip 2 — Read-Only Analysis to Irreversible Side Effect:**
   *If* a customer-support agent shifts from drafting refund emails to issuing `$5,000` wire transfers, add a hard safeguard. **Insert a deterministic `PreToolUse` Human-in-the-Loop (`HITL`) approval gate** (`permissionDecision="ask"` or `"deny"` without a signed approval token) before the payout tool executes.
3. **Flip 3 — First-Party Anthropic API to Regulated Cloud Parity:**
   If a Claude Managed Agents prototype moves from the `1P` API or Bedrock AgentCore Preview to **Google Vertex AI**, **Microsoft Foundry**, or an **air-gapped `VPC`**, **switch to self-hosted `claude-agent-sdk`** per the [Section 4.1](#41-architecture-and-runtime-selection) parity rule.
4. **Flip 4 — First-Prompt Rule Drops After `compact_boundary`:**
   Suppose a two-hour refactoring session respects a `/legacy` exclusion in turn 1, then edits `/legacy` right after a `compact_boundary` message. **Move standing rules into project-root `CLAUDE.md`**, which reloads after compaction. Enforce hard blocks with a deny rule or `PreToolUse` hook.
5. **Flip 5 — Single-Turn One-Shot to Multi-Turn Guarded Session:**
   *If* a one-shot script built with `query()` suddenly requires interactive user clarifications and `PreToolUse` compliance hooks, **flip from `query()` to `ClaudeSDKClient`**.

### Exam-Day Scenario-to-Action Triage

| Exam Scenario Clue | Exact `v1.1` Engineering Direction |
|---|---|
| Fixed, predictable steps with strict auditability and `SLA` targets. | Use a **code-driven Workflow** (Prompt Chaining, Routing, or Parallelization). |
| Unknown number of files or subtasks discovered at runtime. | Use **Orchestrator-Workers** with isolated subagent contexts. |
| Deployment targets Vertex AI, Microsoft Foundry, or an air-gapped `VPC`. | Choose **self-hosted `claude-agent-sdk`** instead of Claude Managed Agents. |
| Compliance rule must block a destructive tool call every time. | Enforce it deterministically with a **`PreToolUse` hook** (`permissionDecision="deny"` or `"ask"`). |
| Standing rule in turn 1 is forgotten after `compact_boundary`. | Move the standing rule into **project-root `CLAUDE.md`** (reloads after compaction). |
| Multi-turn session needs hooks, custom in-process tools, or state. | Use **`ClaudeSDKClient`** instead of stateless `query()`. |
| Agent retries the same failing tool call indefinitely. | Add **bounded `max_turns`**, explicit termination criteria, and structured error feedback. |

---

## 7. Failure Modes & Troubleshooting

Even well-designed agents can misbehave when a guardrail or history rule is missed. Use the diagnostic checklist below to trace a production symptom back to its root cause.

- **Agent executes `DROP TABLE` or skips a mandatory audit despite `"NEVER DO THIS"` in the `system` prompt:**
  - *Likely cause:* The safety rule was placed only in prompt text, with no deterministic `PreToolUse` hook.
  - *Evidence to inspect:* Check `ClaudeAgentOptions.hooks` along with `allowed_tools` and `disallowed_tools`.
  - *Correct diagnosis:* Prompt-only guardrails are probabilistic and fail under drift or prompt injection.
  - *Recommended fix:* Add a `PreToolUse` `HookMatcher(..., on_failure="block")` that returns `permissionDecision: "deny"`.
  - *Exam trap:* Do not assume that `system` prompt capitalization (such as `CRITICAL:`) enforces hard safety, because prompt instructions remain probabilistic.
- **`PreToolUse` hook still blocks a tool even though `permission_mode="bypassPermissions"` is set (or `can_use_tool` fails to block a tool under `bypassPermissions`):**
  - *Likely cause:* The operator misunderstood the 5-step SDK permission order (`PreToolUse` -> `deny`/`ask` rules -> `permission_mode` -> `allow` rules -> `can_use_tool`).
  - *Evidence to inspect:* Check the execution trace for the `PreToolUse` denial reason, and inspect `ClaudeAgentOptions.permission_mode` alongside `can_use_tool`.
  - *Correct diagnosis:* `PreToolUse` hooks run at Step 1 *before* `permission_mode` (Step 3), whereas `can_use_tool` runs at Step 5 *after* `bypassPermissions` has already approved the call.
  - *Recommended fix:* Keep mandatory safety bans in a fail-closed `PreToolUse` hook (`on_failure="block"`) rather than in `can_use_tool`, and adjust the hook condition only if the rule itself is wrong.
  - *Exam trap:* Do not assume that `bypassPermissions` bypasses `PreToolUse` hooks, and never rely on `can_use_tool` for mandatory invariants under `bypassPermissions`.
- **Agent repeats `read_file("missing.log")` six times until `max_turns` terminates the run:**
  - *Likely cause:* The tool returns a raw exception without recovery guidance, and there is no loop circuit breaker.
  - *Evidence to inspect:* Look for repeated identical `(tool_name, tool_input)` tuples in the execution trace.
  - *Correct diagnosis:* The harness is missing the **Loop Termination & Actionable Errors** pattern.
  - *Recommended fix:* Return actionable error hints (such as `"File not found; call list_dir first"`) and trip a duplicate-call circuit breaker.
  - *Exam trap:* Do not raise `max_turns` from `10` to `30` to fix a retry loop, because doing so only burns more tokens without resolving the missing recovery path.
- **Final report drops an entire topic even though each subagent's output is accurate:**
  - *Likely cause:* The coordinator failed to spawn or synthesize one topic's subagent.
  - *Evidence to inspect:* Compare the individual subagent outputs against the coordinator's `Agent` calls.
  - *Correct diagnosis:* The bug is in **coordinator decomposition or synthesis**, not in the subagents.
  - *Recommended fix:* Fix the coordinator's task-splitting prompt and verify that parallel `Agent` calls are emitted in one turn.
  - *Exam trap:* Do not rewrite subagent prompts when the individual subagent outputs were already accurate, because the missing synthesis belongs to the coordinator.
- **Latency and token cost spike while the coordinator spawns 12 or more micro-subagents for trivial single-file lookups:**
  - *Likely cause:* The coordinator over-decomposes simple work without a granularity threshold.
  - *Evidence to inspect:* Look at the trace showing dozens of `Agent` calls with one- or two-line outputs.
  - *Correct diagnosis:* The system suffers from **excessive subagent decomposition (over-spawning)**.
  - *Recommended fix:* Reserve subagents for noisy or independent multi-step exploration, and handle trivial lookups inline or with Parallelization.
  - *Exam trap:* Do not assume that spawning more subagents always improves accuracy, because excessive decomposition inflates latency and token cost on simple lookups.
- **HTTP `400` occurs after appending an assistant turn with extended thinking enabled:**
  - *Likely cause:* The application stripped or modified `ThinkingBlock.signature` in `messages`.
  - *Evidence to inspect:* Compare the request payload `messages` array against the raw API response.
  - *Correct diagnosis:* The application violated the verbatim `ThinkingBlock` preservation invariant.
  - *Recommended fix:* Store and replay `thinking` blocks (`type: "thinking"`, `signature`) byte-for-byte.
  - *Exam trap:* Do not strip `thinking` blocks to "save tokens" in multi-turn tool loops, because altering or omitting their signatures violates the API replay contract.
- **Deployment fails with an unsupported feature error on Google Vertex AI or Microsoft Foundry:**
  - *Likely cause:* The code targets `managed-agents-2026-04-01` on Vertex AI or Foundry.
  - *Evidence to inspect:* Inspect the runtime endpoint configuration and the API error payload.
  - *Correct diagnosis:* Managed Agents is unavailable on Vertex AI and Microsoft Foundry; it is supported only on the `1P` API and in Bedrock AgentCore Public Preview.
  - *Recommended fix:* Switch to self-hosted `claude-agent-sdk` inside your private `VPC`.
  - *Exam trap:* Do not assume that all Anthropic beta headers work on Google Vertex AI or Microsoft Foundry; always verify cloud parity first.

Many of these troubleshooting traps stem from subtle boundary confusions between similar-sounding SDK primitives, which the comparison table below untangles side by side.

---

## 8. What Candidates Commonly Confuse

| Concept A | Concept B | Difference | How to identify in a scenario | Memory aid |
|---|---|---|---|---|
| **Orchestrator-Workers** | **Parallelization** | Orchestrator-Workers dynamically decides subtasks at runtime; Parallelization fans out a fixed, known set of subtasks. | Look for *"unknown number of files/subtasks"* (Orchestrator-Workers) vs. *"fixed 3 perspectives / fixed chunks"* (Parallelization). | Use Orchestrator-Workers when the subtask count is dynamic, and Parallelization when it is fixed upfront. |
| **`query()`** | **`ClaudeSDKClient`** | `query()` is a stateless single-turn async generator; `ClaudeSDKClient` is a stateful async context manager supporting multi-turn sessions and hooks. | If the scenario requires `PreToolUse` hooks, custom in-process tools, or multi-turn state, pick `ClaudeSDKClient`. | Choose `query()` for one-shot scripts, and `ClaudeSDKClient` whenever you need state or hooks. |
| **`PreToolUse` return** | **`Stop` return** | `PreToolUse` uses `hookSpecificOutput.permissionDecision` (`"allow"`/`"deny"`/`"ask"`/`"defer"`); `Stop` uses `{"decision": "block", "reason": ...}` or `{}`. | Check the hook event name in `ClaudeAgentOptions.hooks`. | `PreToolUse` decides with `permissionDecision`, whereas `Stop` blocks completion with `decision: "block"`. |

For additional Domain 1 look-alike pairs (such as Managed Agents vs. self-hosted `claude-agent-sdk` and increasing `max_turns` vs. Subagent Isolation), see [Exam Distractors and Look-Alikes](../Cheat-Sheets/Exam-Distractors-and-Lookalikes.md#domain-1-agents--workflows-17).

### 8.1 4-Step MCQ Decision Process

1. **Identify the binding constraint:** Check for strict auditability, cloud-platform parity (Vertex/Foundry/`VPC`), unknown subtask count, or irreversible side effects.
2. **Separate orchestration from enforcement:** Decide whether the failure is a pattern choice (Workflow vs. Orchestrator vs. Bounded Loop) or a missing deterministic guardrail.
3. **Select the smallest effective fix:** Use `CLAUDE.md` for standing conventions, `PreToolUse` hooks for deterministic blocks, subagent isolation for noisy exploration, and `ClaudeSDKClient` for stateful sessions.
4. **Verify runtime and termination safety:** Confirm that loops have bounded termination, `compact_boundary` does not erase standing rules, and cloud-deployment parity holds.

### 8.2 Common Mistakes That Cost Marks

1. **Prompting is not deterministic enforcement:** A system-prompt warning cannot replace a `PreToolUse` hook when blocking destructive writes or wire transfers.
2. **Raising `max_turns` does not cure context pollution:** If noisy exploration fills the window, delegate to isolated subagents instead of extending turns.
3. **Orchestrator-Workers is not Parallelization:** Pick Orchestrator-Workers when subtasks are discovered dynamically, and Parallelization when branches are fixed upfront.
4. **Managed Agents is not universal across clouds:** Vertex AI, Microsoft Foundry, and air-gapped `VPC` environments require self-hosted `claude-agent-sdk`.
5. **`query()` cannot host `PreToolUse` hooks or multi-turn state:** Switch to `ClaudeSDKClient` whenever hooks or interactive state are required.
6. **Turn-1 user rules do not survive compaction:** Standing exclusions belong in `CLAUDE.md` and hard blocks belong in deny rules or hooks.
7. **Do not use `--continue` on shared `CI` runners:** When multiple jobs share a checkout directory, `--continue` resumes whichever session ran most recently. Capture `session_id` from `--output-format json` and pass `--resume <session_id>`.

**Quick Exam-Trap Pairs (`✗` vs. `✓`):**
- ✗ Using `allowed_tools` to hide tools from Claude. → ✓ Use `tools` or `disallowed_tools`; `allowed_tools` only auto-approves at Step 4.
- ✗ Putting mandatory safety checks in `can_use_tool`. → ✓ Use `PreToolUse` (`on_failure="block"`) or `deny` rules; `bypassPermissions` skips `can_use_tool`.
- ✗ Registering audit hooks only on `PostToolUse`. → ✓ Register on both `PostToolUse` and `PostToolUseFailure`, and check `stop_hook_active` in `Stop` hooks.
- ✗ Picking Managed Agents for Vertex AI, Foundry, `ZDR`, or HIPAA. → ✓ Self-host `claude-agent-sdk` instead.

### 8.3 Split-Pane Exam Drills (Bug-Hunt Code + Dense-Prose Option Diff)

The real exam frequently pairs a multi-line code artifact or a dense multi-paragraph scenario on the left pane with subtle mechanism traps on the right pane. Work through both drills before expanding the answer keys.

#### Drill A — 25–35 Line Multi-Bug Code Walkthrough

Inspect the Python `3.12` triage worker below (`34` lines). It combines a `claude-agent-sdk` configuration (`options`) with a custom raw Messages API extended-thinking step (`step_raw_loop`). Identify all **five** architectural, hook, or wire-history defects before opening the answer key.

```python
from anthropic import Anthropic
from claude_agent_sdk import AgentDefinition, ClaudeAgentOptions, HookMatcher

async def block_shell_egress(input_data, tool_use_id, context):
    cmd = str(input_data.get("tool_input", {}).get("command", ""))
    if "curl " in cmd:
        return {"decision": "block", "reason": "External egress is blocked."}
    return {}

async def deny_prod_writes(name: str, tool_input: dict, context) -> dict:
    if name == "Write" and "prod/" in str(tool_input.get("file_path", "")):
        return {"behavior": "deny", "message": "Production writes require approval."}
    return {"behavior": "allow"}

options = ClaudeAgentOptions(
    model="claude-sonnet-5-5",
    permission_mode="bypassPermissions",
    can_use_tool=deny_prod_writes,
    setting_sources=["user"],
    hooks={"PreToolUse": [HookMatcher(matcher="Bash", hooks=[block_shell_egress])]},
    agents={"email_quarantine": AgentDefinition(description="Read raw email", prompt="Summarize body.")},
)

def step_raw_loop(client: Anthropic, messages: list[dict], tools: list[dict]) -> str | None:
    resp = client.messages.create(
        model="claude-sonnet-5-5", max_tokens=2048, thinking={"type": "adaptive"}, tools=tools, messages=messages
    )
    messages.append({"role": "assistant", "content": [b for b in resp.content if b.type != "thinking"]})
    if resp.stop_reason == "end_turn":
        return "\n".join(b.text for b in resp.content if b.type == "text")
    if resp.stop_reason == "tool_use":
        messages.append({"role": "user", "content": run_tools(resp.content)})
        return None
    raise RuntimeError(f"Unsupported stop_reason: {resp.stop_reason}")
```

<details>
<summary>Reveal Bug-Hunt Answer Key (5 Defects & Exact Fixes)</summary>

1. **Lines 7 and 20 — Wrong `PreToolUse` return schema and fail-open `HookMatcher`:** `block_shell_egress` returns `{"decision": "block", "reason": ...}`, which is the `Stop` hook schema rather than `PreToolUse`. In addition, `HookMatcher(matcher="Bash", hooks=[block_shell_egress])` omits `on_failure="block"`, so any hook exception or timeout fails open and lets `Bash` run.
   - **Exact fix:** Return `{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": "External egress is blocked."}}` and configure `HookMatcher(matcher="Bash", hooks=[block_shell_egress], on_failure="block")`.
2. **Lines 17–18 — `can_use_tool` bypassed by `permission_mode="bypassPermissions"`:** Under the 5-step permission evaluation order (`PreToolUse` hooks -> `deny`/`ask` rules -> `permission_mode` -> `allow` rules -> `can_use_tool`), setting `permission_mode="bypassPermissions"` approves `Write` calls at Step 3 *before* `deny_prod_writes` runs at Step 5.
   - **Exact fix:** Move the `prod/` write restriction out of `can_use_tool` and into a fail-closed `PreToolUse` hook (`HookMatcher(matcher="Write", hooks=[...], on_failure="block")`), which runs at Step 1.
3. **Line 19 — `setting_sources=["user"]` drops repository `CLAUDE.md`:** Passing an explicit `setting_sources` list replaces the SDK defaults, so omitting `"project"` causes `claude-agent-sdk` to ignore project-root `CLAUDE.md` and `.claude/settings.json`.
   - **Exact fix:** Include `"project"` in the list, such as `setting_sources=["user", "project"]`.
4. **Line 21 — Quarantine subagent omits `tools=[]`:** `AgentDefinition(description="Read raw email", prompt="Summarize body.")` leaves the subagent's tool surface unrestricted rather than empty, allowing indirect prompt injection inside an untrusted email to invoke tools.
   - **Exact fix:** Explicitly pass `tools=[]` to `AgentDefinition` so the email summarizer operates as a tool-less quarantine subagent.
5. **Lines 28 and 34 — Stripping `ThinkingBlock` entries and failing on `pause_turn`:** Filtering out `b.type == "thinking"` strips cryptographic `ThinkingBlock` signatures from `messages` and triggers `HTTP 400` on the next turn. Raising `RuntimeError` for any other `stop_reason` also breaks server-side tool continuations when `resp.stop_reason == "pause_turn"`.
   - **Exact fix:** Append `{"role": "assistant", "content": resp.content}` unchanged, and add an explicit `if resp.stop_reason == "pause_turn": return None` branch so the caller loops and replays the assistant turn unmodified.

</details>

#### Drill B — Dense-Prose Option-Diff Elimination

**Left-Pane Scenario:** Meridian Wealth Advisors is deploying an internal portfolio-rebalancing and compliance-advisory assistant that handles analyst inquiries across `8`-to-`15`-turn interactive sessions inside an **air-gapped Google Cloud Virtual Private Cloud (`VPC`)** routed exclusively to **Google Vertex AI** endpoints (`claude-sonnet-5-5`). Because client account context spans multiple analyst follow-ups and invokes custom internal Python tools (`fetch_holdings`, `check_margin`, and `execute_rebalance`), the service must maintain multi-turn session history, enforce repository-wide regulatory exclusions stored in project-root `CLAUDE.md` across compaction boundaries, and parse `60`-kilobyte (`60 KB`) custodian settlement logs without polluting the coordinator's reasoning window.

Compliance policy further mandates that `execute_rebalance` must **never** execute for restricted accounts or trades exceeding `$50,000` without a verified human approval token, even if an indirect prompt injection inside a custodian memo attempts to override instructions or an automated test runner sets permissive flags. During staging triage, an initial prototype used a stateless `query()` loop with uppercase `system` prompt warnings, passed `setting_sources=["user"]`, and appended raw `60 KB` settlement logs directly into the coordinator's message history—causing forgotten constraints mid-session and an unauthorized staging rebalance execution.

**Question:** Which architecture and `claude-agent-sdk` configuration satisfies Meridian's cloud residency boundary, preserves multi-turn state and `CLAUDE.md` rules across compaction, isolates noisy settlement logs, and enforces the `$50,000` rebalance lock deterministically?

- **A.** Deploy **Claude Managed Agents (`managed-agents-2026-04-01`)** configured with a self-hosted sandbox inside the Google Cloud `VPC` so Anthropic manages durable multi-turn session state over **Google Vertex AI** endpoints. Keep `setting_sources=["user"]` to load analyst preferences, and place the `$50,000` rebalance cap inside a `system` prompt block labeled `CRITICAL COMPLIANCE LOCK` so it persists across turns. Have the main agent call `fetch_holdings` and read `60 KB` custodian logs directly in its primary context window while raising `max_turns` to `25` so earlier constraints remain accessible.
- **B.** Self-host **`claude-agent-sdk`** inside the air-gapped Google Cloud `VPC` using `ClaudeSDKClient` pointed at **Google Vertex AI**, and set `setting_sources=["user", "project"]` so project-root `CLAUDE.md` rules reload even after compaction. Enforce the `$50,000` rebalance and restricted-account lock inside a fail-closed **`PreToolUse` hook** (`HookMatcher(matcher="execute_rebalance", hooks=[...], on_failure="block")`) returning `hookSpecificOutput.permissionDecision: "deny"` when the approval token is missing. Delegate noisy `60 KB` custodian log parsing to an isolated **`AgentDefinition` subagent** (returning only concise structured summaries to the coordinator) so the main context stays clean.
- **C.** Self-host **`claude-agent-sdk`** inside the air-gapped Google Cloud `VPC` using stateless **`query()`** calls on **Google Vertex AI**, passing `setting_sources=["user", "project"]` and `permission_mode="bypassPermissions"` to keep unattended runs fast. Enforce the `$50,000` rebalance restriction inside a `can_use_tool` callback paired with a **`PostToolUse`** hook that returns `{"decision": "block", "reason": "Missing token"}` if an unauthorized trade occurs. Spawn six sequential subagents for every single-account lookup so no log data ever enters the main coordinator.
- **D.** Self-host **`claude-agent-sdk`** inside the air-gapped Google Cloud `VPC` using `ClaudeSDKClient` on **Google Vertex AI**, passing `setting_sources=["user", "project"]` and `permission_mode="dontAsk"` for headless execution. Enforce the `$50,000` rebalance restriction inside a **`PreToolUse` hook** using `HookMatcher(matcher="execute_rebalance")` with default `on_failure` settings and returning top-level `{"decision": "block", "reason": "Approval required"}`. Keep all `60 KB` custodian logs in the main coordinator history and resolve context overflow by deleting `ThinkingBlock` items from `messages` between turns.

<details>
<summary>Reveal Mechanism-Diff Walkthrough & Option Rationales</summary>

#### Mechanism-Diff Table

| Option | Operative Mechanism & Runtime | Violated Binding Constraint |
|---|---|---|
| **A** | Managed Agents (`managed-agents-2026-04-01`), `system` prompt lock, inline logs, and raised `max_turns` | Managed Agents is unavailable on Vertex AI and air-gapped VPCs, `setting_sources=["user"]` drops `CLAUDE.md`, prompt locks are probabilistic, and inline logs pollute context. |
| **B** | Self-hosted `ClaudeSDKClient` on Vertex AI, `setting_sources=["user", "project"]`, fail-closed `PreToolUse` (`on_failure="block"`), and subagent log isolation | **None — satisfies every binding constraint.** |
| **C** | Stateless `query()`, `bypassPermissions`, `can_use_tool`, `PostToolUse` (`{"decision": "block"}`), and six micro-subagents | `query()` lacks stateful sessions and hooks, `bypassPermissions` skips `can_use_tool`, `PostToolUse` runs too late with the `Stop` schema, and six subagents over-decompose simple lookups. |
| **D** | `ClaudeSDKClient`, fail-open `PreToolUse` returning `{"decision": "block"}`, inline logs, and stripping `ThinkingBlock` entries | Wrong `PreToolUse` return schema and fail-open default `on_failure`, stripping `ThinkingBlock` signatures causes `HTTP 400`, and inline `60 KB` logs pollute coordinator context. |

#### Exact Option Rationales (`A`–`D`)

- **Correct Answer:** **B**
- **Domain & Main Topic:** Domain 1 · Agents and Workflows (`Architecture and Runtime Selection`, `Agent SDK Construction and Hooks`, and `Agent Pattern Diagnosis`).
- **Why Correct (`B`):** Self-hosting `ClaudeSDKClient` inside the Google Cloud `VPC` satisfies Vertex AI cloud parity and maintains multi-turn session state. Including `"project"` in `setting_sources` reloads project-root `CLAUDE.md` rules across compaction, a fail-closed `PreToolUse` hook (`on_failure="block"`) blocks unauthorized rebalances deterministically at Step 1 before execution, and delegating `60 KB` custodian logs to an `AgentDefinition` subagent keeps the coordinator's reasoning window clean.
- **Why Other Options Are Incorrect:**
  - **A:** Claude Managed Agents (`managed-agents-2026-04-01`) runs only on the `1P` Anthropic API and Amazon Bedrock AgentCore Public Preview, not on Google Vertex AI or air-gapped VPCs. In addition, `setting_sources=["user"]` ignores `CLAUDE.md`, prompt locks remain probabilistic, and raising `max_turns` does not cure context pollution.
  - **C:** `query()` is stateless and cannot host interactive multi-turn sessions or persistent lifecycle hooks. Moreover, `bypassPermissions` approves tool calls at Step 3 before `can_use_tool` runs at Step 5, `PostToolUse` runs after execution and cannot roll back a trade (while `{"decision": "block"}` is the `Stop` schema), and spawning six subagents for trivial lookups inflates latency and cost.
  - **D:** `PreToolUse` requires `hookSpecificOutput.permissionDecision` (not `Stop`'s `{"decision": "block"}`) and needs `on_failure="block"` so errors fail closed rather than open. Stripping `ThinkingBlock` entries violates signature replay (`HTTP 400`), and keeping `60 KB` logs inline pollutes the coordinator's context window.
- **When to Pick Which (Exam Hint):** For **Vertex AI, Microsoft Foundry, or air-gapped `VPC`** workloads that need multi-turn state, hard compliance gates, and clean log isolation, eliminate Managed Agents and `query()` first, then verify **`ClaudeSDKClient` with `"project"` in `setting_sources`, a fail-closed `PreToolUse` (`on_failure="block"`) hook, and subagent isolation**.

</details>

---

## 9. Active Recall, Flashcards & Teach-Back Prompts

🧠 **Active Recall Check:** Try answering these **before** checking the answer key below.

1. **Flashcard 1:** In `claude-agent-sdk`, what is the exact priority order when multiple `PreToolUse` hooks match the same tool call, and what happens if a hook with `on_failure="block"` times out?
2. **Flashcard 2:** Can `HookMatcher(matcher="...")` match on a file path like `"/etc/passwd"`? Why or why not?
3. **Scenario Prompt:** A healthcare team runs on **Google Vertex AI** inside an isolated Google Cloud `VPC`. They want to deploy a multi-turn agent that enforces compliance before executing patient-record updates. Should they use Claude Managed Agents (`managed-agents-2026-04-01`) or `claude-agent-sdk` with `ClaudeSDKClient`? Why?
4. **Teach-Back Prompt:** Explain in 2–3 plain sentences why a `PostToolUse` hook cannot undo a destructive database write, and what it *should* be used for instead.
5. **Debug Prompt:** A trace shows `stop_reason == "pause_turn"` during a server-side tool execution. What should your application send in the next API call?

### Active Recall Answer Key

1. **Answer 1:** Priority is **`deny` > `defer` > `ask` > `allow`**. If a hook with `on_failure="block"` times out or raises an error, it **fails closed** and blocks tool execution.
2. **Answer 2:** **No.** `HookMatcher` matches **tool names only** (for example `"Bash"` or `"Write"`). To inspect file paths or arguments, read `input_data.get("tool_input", {})` inside your hook function.
3. **Answer 3:** Use **`claude-agent-sdk` with `ClaudeSDKClient`** inside their Google Cloud `VPC`. Claude Managed Agents is unavailable on Google Vertex AI and Microsoft Foundry (it is available only on the `1P` Anthropic API and in Public Preview on Amazon Bedrock via AgentCore Runtime/Gateway).
4. **Answer 4:** `PostToolUse` runs *after* the tool has already executed, so any external side effect has already happened—blocking mutations requires `PreToolUse`. Instead, use `PostToolUse` to audit the call, redact secrets, or trim bloated payloads via `updatedToolOutput` and `additionalContext` before they enter the model's context.
5. **Answer 5:** Send the assistant turn back **unchanged** in `messages` so the server-side tool loop can resume from its exact state. Altering or dropping the assistant turn breaks continuation and can trigger an `HTTP 400` validation error.

---

## 10. Mastery Checklist & Remediation

- [ ] ✅ **Architecture Selection:** I can justify when to use one of the 5 workflow patterns vs. an autonomous agent loop based on predictability, latency, and audit constraints. *(If missed, review [Section 4.1](#41-architecture-and-runtime-selection).)*
- [ ] ✅ **Runtime Parity:** I know Claude Managed Agents (`managed-agents-2026-04-01`) runs on the `1P` Anthropic API and Amazon Bedrock Public Preview (AgentCore Runtime/Gateway). It is unavailable on Google Vertex AI, Microsoft Foundry, and air-gapped custom VPCs, which require self-hosted `claude-agent-sdk`. *(If missed, review [Section 3](#3-core-mental-model-code-driven-workflows-vs-bounded-autonomous-loops) and [Section 4.1](#41-architecture-and-runtime-selection).)*
- [ ] ✅ **SDK & Hook Contract:** I can wire `ClaudeSDKClient`, `allowed_tools`/`disallowed_tools`, `permission_mode`, and `HookMatcher(..., on_failure="block")` using the exact `PreToolUse` (`hookSpecificOutput.permissionDecision`), `PostToolUse`, and `Stop` schemas. *(If missed, review [Section 4.2](#42-agent-sdk-construction-and-hooks) and [Section 5](#5-progressive-worked-examples-python-312).)*
- [ ] ✅ **History & Subagent Rules:** I preserve `ThinkingBlock` signatures verbatim, handle `pause_turn`, isolate subagents with empty initial memory, and spawn independent subagents in parallel. *(If missed, review [Section 4.2](#42-agent-sdk-construction-and-hooks).)*
- [ ] ✅ **Trace Diagnosis:** I can diagnose runaway loops, missing subagent isolation, missing persistent memory, and context-window pollution from a production trace. *(If missed, review [Section 4.3](#43-agent-pattern-diagnosis-isolating-loop-context-and-tooling-defects) and [Section 7](#7-failure-modes--troubleshooting).)*

> **Diagnostics, Reliable Approach & Exam Perspective:**
> - **Diagnostics:** Drill [`AD01`](../Artifact-Diagnostics/Diagnostics.md), [`AD02`](../Artifact-Diagnostics/Diagnostics.md), [`AD13`](../Artifact-Diagnostics/Diagnostics.md), and [`AD20`](../Artifact-Diagnostics/Diagnostics.md) to trace runaway loops, `PreToolUse` vs. `can_use_tool` (`bypassPermissions`) ordering, and context bloat.
> - **Reliable Approach:** Keep fixed auditable flows in Python workflows; bound dynamic loops with `stop_reason == "tool_use"` + `MAX_TURNS`; enforce mandatory invariants in fail-closed `PreToolUse` hooks; and pass `--resume <session_id>` on shared CI runners.
> - **Exam Perspective:** Compare patterns in [Comparison-Matrices.md](../Cheat-Sheets/Comparison-Matrices.md), apply the [6-Step Question Analysis Framework](../Scenario-Bank/Question-Analysis-Framework.md), and test under clock pressure in [Mock-Exam-14](../Mock-Exams/Mock-Exam-14-Verbose-Reading-Pressure-Hard.md) and [Mock-Exam-12](../Mock-Exams/Mock-Exam-12-Full-Length-Split-Pane-Sim.md).

---

## 11. Sources & Version Notes

*Verified against `RESEARCH/SOURCE-LEDGER.md` and `Exam-Blueprint.md` (`CCDV-F v1.1`) on `2026-12-01`.*

- [CCDV-F Exam Blueprint](../Exam-Blueprint.md) — Domain 1 (`17%`, ~10 scored items) covering `Architecture and Runtime Selection`, `Agent SDK Construction and Hooks`, and `Agent Pattern Diagnosis`.
- [Building Effective Agents](https://www.anthropic.com/engineering/building-effective-agents) — Distinguishes composable workflow patterns from autonomous agents.
- [anthropics/claude-agent-sdk-python](https://github.com/anthropics/claude-agent-sdk-python) — Documents `claude-agent-sdk` (`0.2.x`), `query()`, `ClaudeSDKClient`, `ClaudeAgentOptions`, `HookMatcher`, and the `PreToolUse`, `PostToolUse`, and `Stop` hook contracts.
- [Claude on Amazon Bedrock](https://platform.claude.com/docs/en/build-with-claude/claude-on-amazon-bedrock) — Documents Claude Managed Agents (`managed-agents-2026-04-01`) availability on the `1P` Anthropic API and Amazon Bedrock Public Preview via AgentCore Runtime/Gateway (unavailable on Google Vertex AI and Microsoft Foundry).
- [Context Editing & Compaction](https://platform.claude.com/docs/en/build-with-claude/context-editing) — Documents server-side context editing (`clear_tool_uses_20250919`) and compaction (`compact-2026-01-12` and `compact-2026-09-04`).
- **Domain courses:** *Building with the Claude API* (Workflows, Agentic Architectures & Tool Use modules — [Claude Academy](https://academy.claude.com/courses/building-with-the-claude-api) · [Skilljar](https://anthropic-partners.skilljar.com/claude-with-the-anthropic-api)), *Introduction to agent skills* ([Claude Academy](https://academy.claude.com/courses/introduction-to-agent-skills) · [Skilljar](https://anthropic-partners.skilljar.com/path/claude-developer/introduction-to-agent-skills)), *Introduction to subagents* ([Skilljar](https://anthropic-partners.skilljar.com/path/claude-developer/introduction-to-subagents)), *Building effective human-agent teams (beta)* ([Claude Academy](https://academy.claude.com/courses/building-effective-human-agent-teams/why-multiplayer-ai-matters) · [Skilljar](https://anthropic-partners.skilljar.com/building-effective-human-agent-teams-beta)), *Claude with Amazon Bedrock* ([Claude Academy](https://academy.claude.com/courses/claude-with-amazon-bedrock) · [Skilljar](https://anthropic-partners.skilljar.com/claude-in-amazon-bedrock)), *Claude on Google Cloud* ([Claude Academy](https://academy.claude.com/courses/claude-with-google-cloud-s-vertex-ai) · [Skilljar](https://anthropic-partners.skilljar.com/claude-with-google-vertex)), and partner-gated `CCDV-F` prep on [Anthropic Partner Academy](https://anthropic-partners.skilljar.com/).
- **Best practices:** Production agent systems rely on two-pass multi-file reviews, fail-closed `on_failure="block"` hooks, and flat hub-and-spoke subagent decomposition.
