# 📓 `CCDV-F` Error Notebook & Mistakes Log

Turn every missed question, lucky guess, or debugging mistake into a permanent rule. Use **Part 1** for fast MCQ traps and **Part 2** for deeper engineering post-mortems across [Progressive-Exercises.md](./Scenario-Bank/Progressive-Exercises.md), [Diagnostics.md](./Artifact-Diagnostics/Diagnostics.md), and your own API/SDK labs.

---

## 1. Quick MCQ Trap Template

```markdown
### [Date] — Item ID / Domain (e.g., Mock-14 M8 · D4)
- ❌ **What I chose:** Option X
- 🧲 **Why it looked right:** <The surface cue that tempted me>
- ✅ **Correct answer:** Option Y
- 🔑 **Root-cause rule:** <The underlying API/agent/security invariant I missed>
- ⚡ **Verification check:** <How I will spot this trap in 5 seconds on exam day>
```

### 8 High-Yield Foundations Traps (Pre-Populated)

| # | Domain | Trap / Tempting Distractor | Correct Engineering Rule | Study Guide Remediation |
|---|---|---|---|---|
| **1** | **D2** (`Integration Resilience`) | Stopping stream assembly on `content_block_stop` and ignoring `message_delta.stop_reason`. | `content_block_stop` only ends *one* block (e.g., a thinking or tool-use block). Always treat `message_stop` as terminal and inspect `message_delta.delta.stop_reason` (`"max_tokens"` means truncated). | [D2 §4.1](./Domain-Study-Guides/D2-Applications-and-Integration.md#41-messages-api-mechanics) |
| **2** | **D5** (`Cost Diagnosis`) | Putting a single `cache_control` breakpoint at the very end of the request (after the user's question). | Prompt caching requires an **exact prefix match**. Placing a breakpoint after per-request text makes every prefix unique (`0%` cache hits). Layer breakpoints by change cadence (`Tools -> System -> Static Messages`). | [D5 §4.3](./Domain-Study-Guides/D5-Model-Selection-and-Optimization.md#43-cost-diagnosis-and-layered-prompt-caching) |
| **3** | **D5** (`Generation Mechanics`) | Passing `thinking={"type": "enabled", "budget_tokens": 4096}` or an assistant prefill on Claude `4.7+` / `5.x`. | Claude `4.7+` and `5.x` reject manual `budget_tokens` with `HTTP 400`—use `thinking={"type": "adaptive"}` + `output_config={"effort": "medium"}`. Assistant prefill returns `400` on `4.6+`. | [D5 §4.1](./Domain-Study-Guides/D5-Model-Selection-and-Optimization.md#41-generation-mechanics-and-model-options) |
| **4** | **D1** (`SDK & Hooks`) | Adding a polite system-prompt instruction ("Always run tests before committing") to enforce a critical rule. | Prompts are advisory, not deterministic. Use **Agent SDK / Claude Code Hooks** (`PreToolUse`, `on_failure="block"`, exit code `2`) so forbidden actions cannot execute. | [D1 §4.2](./Domain-Study-Guides/D1-Agents-and-Workflows.md#42-agent-sdk-construction-and-hooks) |
| **5** | **D8** (`Tool Design`) | Writing a vague tool description ("Looks up an order") and adding a second tool (`lookup_by_name`) when the model guesses wrong. | Fix the parameter description, format constraint, and example *inside the tool schema*, instruct the model to ask when missing, and return a structured error naming the expected format. | [D8 §4.1](./Domain-Study-Guides/D8-Tools-and-MCP.md#41-tool-design-and-response-shaping) |
| **6** | **D8** (`Capability Selection`) | Using a built-in tool or pasting data into the system prompt when multiple apps need a shared internal REST API. | Use an **`MCPServer`** (`from mcp.server import MCPServer`) when external I/O must be shared across multiple Claude applications and maintained independently; use a **Skill** (`SKILL.md`) for portable procedural playbooks. | [D8 §4.3](./Domain-Study-Guides/D8-Tools-and-MCP.md#43-capability-mechanism-selection-choosing-between-tools-mcp-skills-hooks-and-subagents) |
| **7** | **D6** (`Structured Output`) | Passing both `output_config={"format": ...}` and `citations={"enabled": True}` in the same Messages API call, or skipping defensive parsing on free-text fallbacks. | `output_config.format` is incompatible with Citations. Always validate structured JSON with Pydantic and wrap any free-text fallback in defensive parsing rather than trusting confident output. | [D6 §4.3](./Domain-Study-Guides/D6-Prompt-and-Context-Engineering.md#43-structured-output-and-defensive-parsing) |
| **8** | **D7** (`Prompt Injection`) | Relying on higher temperature, a larger model, or a polite system-prompt warning to stop indirect prompt injection. | Treat retrieved web/PDF/tool text as **untrusted data**, separate it structurally (XML tags/roles), and enforce **least-privilege + deterministic hooks** so injected instructions cannot invoke sensitive tools. | [D7 §4.1](./Domain-Study-Guides/D7-Security-and-Safety.md#41-prompt-injection-and-jailbreak-defense) · [§4.2](./Domain-Study-Guides/D7-Security-and-Safety.md#42-deterministic-guardrails-and-least-privilege) |

---

## 2. Engineering Post-Mortem Log

```markdown
### [YYYY-MM-DD] — Short Title (Domain(s) · Source Item)
- **What I assumed / implemented:** <Your initial choice, code snippet, or mental model>
- **What actually happened (or failed):** <Exact error, cost spike, security gap, or constraint violation>
- **Root cause:** <The underlying API, SDK, or architectural invariant>
- **Correct reasoning & fix:** <How to solve it and why alternatives fail>
- **Prevention rule:** <A 1-sentence check to catch this before shipping or answering>
```

### Seeded Engineering Post-Mortems

#### 2026-12-26 — Approving a Model Upgrade on Aggregate Eval Mean (`D4` + `D5`)
- **What I assumed / implemented:** Upgraded from `claude-sonnet-4-5-20250929` to a `5.x` snapshot after an LLM-as-judge eval showed overall accuracy rising from `91%` to `94%`.
- **What actually happened (or failed):** Production enterprise multi-currency invoices failed at `35%`, and the judge only agreed with human raters at $\kappa = 0.52$.
- **Root cause:** **Simpson's Paradox** (aggregate mean masked a cohort regression) paired with an uncalibrated judge ($\kappa < 0.70$) and missing deterministic arithmetic assertions.
- **Correct reasoning & fix:** Change one variable at a time, run **per-slice regression evals** with `5–10%` stratified human audits, calibrate judges to $\kappa \ge 0.70$ on held-out data, and enforce deterministic Python assertions for currency/math fields.
- **Prevention rule:** Never approve a model or parameter change on aggregate mean or uncalibrated judge scores alone.

#### 2026-12-26 — Relying on `can_use_tool` Under `bypassPermissions` (`D1` + `D7`)
- **What I assumed / implemented:** Enabled `permission_mode="bypassPermissions"` for speed in `claude-agent-sdk` and put a SQL safety check inside `can_use_tool`.
- **What actually happened (or failed):** Destructive SQL still executed during red-team testing because `can_use_tool` never ran.
- **Root cause:** SDK permission evaluation runs in a fixed 5-step order (`PreToolUse` hooks -> `deny`/`ask` rules -> `permission_mode` -> `allow` rules -> `can_use_tool`), so `bypassPermissions` approves at step 3 before step 5.
- **Correct reasoning & fix:** Move mandatory security checks into a fail-closed **`PreToolUse` hook** (`on_failure="block"`) and isolate untrusted external content in a tool-less quarantine subagent (`tools=[]`).
- **Prevention rule:** Mandatory invariants belong in `PreToolUse` hooks (step 1), never in `can_use_tool` (step 5) or advisory prompt warnings.

#### 2026-12-26 — Parsing Structured JSON on `HTTP 200` Without Checking `stop_reason` (`D2` + `D6`)
- **What I assumed / implemented:** Called `json.loads(response.content[0].text)` whenever `client.messages.create(...)` returned `HTTP 200` with `output_config.format`.
- **What actually happened (or failed):** Occasional `IndexError` / `JSONDecodeError` crashes in production when thinking blocks appeared at index `0` or when `stop_reason` was `max_tokens` or `schema_enforcement_failed`.
- **Root cause:** `HTTP 200` does not guarantee complete or schema-valid output (`5.6` models return `HTTP 200` with `stop_reason == "schema_enforcement_failed"`), and `content[0]` may be a `thinking` block.
- **Correct reasoning & fix:** Always inspect `stop_reason` first (handling `end_turn`, `max_tokens`, `refusal`, `pause_turn`, and `schema_enforcement_failed`), filter content blocks by `block.type == "text"`, and run Python business-rule validation after `json.loads()`.
- **Prevention rule:** Treat `stop_reason` and `block.type` checks as mandatory before parsing any model response.
