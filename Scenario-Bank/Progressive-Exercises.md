# 🏋️ Progressive Scenario Exercises: Level 1 → Level 3 (`CCDV-F v1.1`)

Use these three-tier exercises to build mastery across **all eight exam domains (`D1`–`D8`)** from **Level 1 (Core Concepts & Code Reading)** to **Level 2 (Troubleshooting & Trade-Offs)** to **Level 3 (Dense Multi-Constraint Split-Pane Problems, including `Select TWO`)**.

Before opening any hidden answer, apply the [6-Step Question Analysis Framework](./Question-Analysis-Framework.md): identify what is asked, separate the root cause from the symptom, list the binding constraints, and explicitly explain why each wrong option fails.

---

## Level 1 — Understanding (Concepts, Mechanisms & Code Interpretation across `D1`–`D8`)

### L1-1 · Prompt & Context Engineering (`D6`)
A `claude-sonnet-5-5` request defines `tools` (`2,400` tokens), a static `system` prompt (`1,800` tokens), and a dynamic user message (`300` tokens). You place a single `cache_control: {"type": "ephemeral"}` block on the `system` prompt. On the second request, `tools` and `system` are identical, but the user message changes. What happens to the `tools` and `system` tokens?

<details>
<summary>Step-by-Step Answer & Exam Hint</summary>

- **Answer:** Both `tools` and `system` (`4,200` tokens total) are served from the prompt cache (`cache_read_input_tokens = 4200`), saving `90%` on those input tokens.
- **Step-by-step reasoning:**
  1. Prompt caching hashes the **exact cumulative prefix** in request order: `Tools -> System -> Messages`.
  2. Placing `cache_control` on `system` caches everything up to and including `system`, even though the `user` message afterward changes.
  3. The cached prefix (`4,200` tokens) clears the `512`-token minimum cache floor on `claude-sonnet-5-5`.
- **When to pick which (Exam Hint):** Place cache breakpoints *before* dynamic per-request user text—never after it—so every repeat call shares the exact same prefix hash.

</details>

### L1-2 · Applications & Integration (`D2`)
Inspect this Server-Sent Events (`SSE`) stream handler snippet. What bug occurs when `thinking` is enabled?

```python
for event in stream:
    if event.type == "content_block_delta" and event.delta.type == "text_delta":
        chunks.append(event.delta.text)
    elif event.type == "content_block_stop":
        break
```

<details>
<summary>Step-by-Step Answer & Exam Hint</summary>

- **Answer:** The loop stops after the **first** block (`thinking` at `index=0`) finishes, so it silently drops the entire `text` response at `index=1`.
- **Step-by-step reasoning:**
  1. When thinking is enabled, Claude emits a `thinking` block first and a `text` block second inside the same message.
  2. `content_block_stop` only indicates that *one* block finished—not that the whole message finished.
  3. The loop must keep reading until **`message_stop`**, then inspect `message_delta.delta.stop_reason` to confirm the message ended cleanly.
- **When to pick which (Exam Hint):** Always distinguish `content_block_stop` (end of one block) from `message_stop` (end of the entire response).

</details>

### L1-3 · Evaluation, Testing & Debugging (`D4`)
An automated nightly Continuous Integration (`CI`) pipeline runs a multi-step agent `5` times per test case (`k = 5`). Should the production release gate require `pass@5 >= 0.95` or `pass^5 >= 0.95`?

<details>
<summary>Step-by-Step Answer & Exam Hint</summary>

- **Answer:** Require **`pass^5 >= 0.95`** (calculated as `p^5`), because unattended production workflows must succeed reliably on **every** attempt.
- **Step-by-step reasoning:**
  1. `pass@5` (`1 - (1 - p)^5`) asks whether *at least one* of five attempts succeeded. A flaky agent with only a `50%` single-run success rate still achieves `pass@5 = 0.97`.
  2. `pass^5` asks whether *all five* attempts succeeded. A `50%` agent drops to `pass^5 = 0.03`, exposing flakiness immediately.
- **When to pick which (Exam Hint):** Use **`pass@k`** for human-in-the-loop exploration where one good draft suffices; use **`pass^k`** for unattended production consistency gates.

</details>

### L1-4 · Claude Code (`D3`)
A team stores shared project rules in `.claude/settings.json` with `allow: ["Bash(pytest *)"]`, and a developer adds `deny: ["Bash(pytest *)"]` in `~/.claude/settings.json`. When Claude Code attempts to run `pytest`, what happens?

<details>
<summary>Step-by-Step Answer & Exam Hint</summary>

- **Answer:** `pytest` is **denied**.
- **Step-by-step reasoning:**
  1. Settings files merge across scopes (enterprise managed policy, user, project, and local).
  2. For permission rules, **`deny` always overrides `allow`** regardless of which scope is more specific.
- **When to pick which (Exam Hint):** Never assume a project-level `allow` rule can override a user-level or enterprise-level `deny` rule.

</details>

### L1-5 · Security & Safety (`D7`)
A Claude Code `PreToolUse` hook script detects a forbidden `rm -rf` command, prints an explanation to `stderr`, and exits with code **`1`**. Does the command execute?

<details>
<summary>Step-by-Step Answer & Exam Hint</summary>

- **Answer:** **Yes, the command still executes.**
- **Step-by-step reasoning:**
  1. In Claude Code hooks, exit code `1` signals a non-blocking hook error that is logged without stopping tool execution.
  2. Only **exit code `2`** deterministically blocks the tool call and sends the `stderr` message back to Claude as feedback.
- **When to pick which (Exam Hint):** On hook exit-code questions, `0` allows execution, `1` logs a non-blocking error, and **`2` blocks execution**.

</details>

### L1-6 · Tools & MCP (`D8`)
A Model Context Protocol (`MCP`) server tool named `search_invoices(customer_id)` executes a valid SQL query that finds `0` matching invoices. Should it return `isError: True` or `isError: False`?

<details>
<summary>Step-by-Step Answer & Exam Hint</summary>

- **Answer:** Return **`isError: False`** with a structured empty result such as `{"invoices": [], "count": 0}`.
- **Step-by-step reasoning:**
  1. Finding zero rows is a valid business outcome, not a database or network crash.
  2. Setting `isError: True` tells Claude the tool call failed, which triggers unnecessary retry loops until `max_turns` expires.
- **When to pick which (Exam Hint):** Reserve `isError: True` for actual execution failures (timeouts, invalid arguments, permission errors), never for valid empty search results.

</details>

### L1-7 · Agents and Workflows (`D1`)
A developer needs to build a one-off script that sends a single prompt and prints the final answer, versus a multi-turn coding agent that maintains session history, loads custom `@tool` servers, and runs `PreToolUse` hooks. Which `claude-agent-sdk` entrypoint fits each case?

<details>
<summary>Step-by-Step Answer & Exam Hint</summary>

- **Answer:** Use **`query()`** for the one-off stateless call, and **`ClaudeSDKClient`** for the multi-turn agent with custom tools and hooks.
- **Step-by-step reasoning:**
  1. `query()` is a lightweight, stateless helper designed for single-turn requests without persistent session orchestration.
  2. `ClaudeSDKClient` maintains multi-turn session state, registers custom `@tool` servers, and attaches deterministic `PreToolUse` / `PostToolUse` hooks via `HookMatcher`.
- **When to pick which (Exam Hint):** Stateless single call → `query()`. Stateful session with hooks, custom tools, or interrupts → `ClaudeSDKClient`.

</details>

### L1-8 · Model Selection and Optimization (`D5`)
A developer migrates a working request from `claude-sonnet-4-5-20250929` to `claude-sonnet-5-5`, keeping `temperature=0.0` and `thinking={"type": "enabled", "budget_tokens": 2048}`. Why does the API immediately return `HTTP 400`?

<details>
<summary>Step-by-Step Answer & Exam Hint</summary>

- **Answer:** Both **`temperature=0.0`** and **`thinking.budget_tokens`** are rejected with `HTTP 400` on `4.7+` and `5.x` models.
- **Step-by-step reasoning:**
  1. On newer Claude models (`4.7+` and `5.x`), manual sampling parameters (`temperature`, `top_p`, `top_k`) are removed and must be omitted from the request.
  2. Manual thinking budgets (`{"type": "enabled", "budget_tokens": ...}`) are replaced by **adaptive thinking** (`thinking={"type": "adaptive"}`) controlled via **`output_config={"effort": "..."}`**.
- **When to pick which (Exam Hint):** Whenever you see `HTTP 400` right after upgrading to `4.7+` or `5.x`, scan first for `temperature`, `budget_tokens`, or assistant prefill (`4.6+`).

</details>

---

## Level 2 — Application (Scenarios, Config Troubleshooting & Trade-Offs across `D1`–`D8`)

### L2-1 · Model Selection & Context Cliffs (`D5` and `D6`)
**Scenario:** A document-Q&A service uses `claude-haiku-5-5` to answer questions over a `75,000`-token static policy manual with `1,500`-token user questions and `3,000` tokens of tool schemas. After adding `15,000` tokens of chat history and `12,000` tokens of retrieved logs, total input tokens per call reach `106,500`. Latency is acceptable, but monthly spend jumped nearly `5x`.

**Task:** Diagnose the cost cliff and compare two fixes: (1) enabling `clear_tool_uses_20250919` while caching the `75K` manual, versus (2) switching to `claude-opus-4-7`.

<details>
<summary>Step-by-Step Solution & Trade-Off Analysis</summary>

- **Root Cause:** Crossing **`100,000` input tokens** on `claude-haiku-5-5` triggers a **`5x` input price cliff**.
- **Step-by-step fix:**
  1. Keep `claude-haiku-5-5` because answer quality and latency are already acceptable.
  2. Place a `cache_control` breakpoint at the end of the static `Tools -> System -> 75K Policy Manual` prefix so repeat reads save `90%`.
  3. Enable `clear_tool_uses_20250919` (or cap chat history) so total input tokens stay safely **below `100,000`**.
- **Why switching to `claude-opus-4-7` is worse:** Upgrading to Opus raises the base per-token cost dramatically without fixing the unbounded history growth.
- **When to pick which (Exam Hint):** Optimize context size and prompt caching *before* switching model tiers—and never upgrade to Opus just to solve a Haiku billing cliff.

</details>

### L2-2 · Eval Calibration & Failure Diagnosis (`D4`)
**Scenario:** Your team upgrades from `claude-sonnet-4-5-20250929` to a `5.x` snapshot. An LLM-as-judge evaluation using `claude-sonnet-5-5` reports a `94%` pass rate on `200` golden cases, up from `91%`. After production deployment, enterprise customers report `35%` failures on multi-currency invoices, and manual review shows the judge agrees with human raters at `Cohen's kappa = 0.52`.

**Task:** Identify both evaluation failures and the two required fixes.

<details>
<summary>Step-by-Step Solution & Trade-Off Analysis</summary>

- **Failure 1 (Simpson's Paradox / Masked Slice Regression):** The aggregate `94%` score hid a `35%` failure rate on the multi-currency invoice slice. **Fix:** Track **per-slice regression evals** and perform **5–10% stratified human audits** across important customer or format segments.
- **Failure 2 (Uncalibrated Judge):** `Cohen's kappa = 0.52` falls well below the **`0.70`** calibration threshold, so the judge cannot be trusted as a release gate. **Fix:** Refine the rubric against human-labeled examples (including swapped-order tests to catch position bias) until held-out `kappa >= 0.70`, and use **deterministic Python assertions** for currency and arithmetic checks.
- **When to pick which (Exam Hint):** Aggregate scores hide cohort regressions—pair per-slice metrics with deterministic checks for objective fields and a calibrated (`kappa >= 0.70`) judge for subjective quality.

</details>

### L2-3 · Claude Code CI/CD & Plugin Failure (`D3`)
**Scenario:** A GitHub Actions job runs `claude -p "Review this PR" --output-format stream-json --permission-mode dontAsk`. On a clean Ubuntu runner, two errors occur: (1) the command immediately crashes complaining about `--output-format stream-json`, and (2) the team's shared security-audit plugin declared in `.claude/settings.json` (`extraKnownMarketplaces`) never loads its skills.

**Task:** Identify both configuration bugs and write the corrected CI setup.

<details>
<summary>Step-by-Step Solution & Trade-Off Analysis</summary>

- **Bug 1:** Headless streaming JSON (`claude -p ... --output-format stream-json`) requires the **`--verbose`** flag.
- **Bug 2:** Declaring `extraKnownMarketplaces` and `enabledPlugins` in `.claude/settings.json` registers plugins for interactive trust, but a clean CI runner must explicitly run **`claude plugin install <plugin>`** before calling `claude -p`.
- **Corrected Setup:**
  ```bash
  claude plugin install security-audit@company-marketplace
  claude -p "Review this PR" --output-format stream-json --verbose --permission-mode dontAsk
  ```
- **When to pick which (Exam Hint):** Clean CI runner + `stream-json` → always add `--verbose`. Clean CI runner + team plugins → always run `claude plugin install` first.

</details>

### L2-4 · Applications & Integration Resilience (`D2`)
**Scenario:** A backend worker submits `5,000` nightly document-classification jobs using `client.messages.batches.create(...)`. Two bugs appear in production: (1) several items omit `max_tokens` expecting a default and fail validation, and (2) the worker zips `batch_results[i]` with `input_docs[i]` by list position, assigning classifications to the wrong documents.

**Task:** Fix both bugs using documented Batch API semantics.

<details>
<summary>Step-by-Step Solution & Trade-Off Analysis</summary>

- **Fix 1 (Explicit Token Cap):** Every individual request inside `batches.create` must explicitly specify **`max_tokens >= 1`** because there is no omitted default.
- **Fix 2 (Out-of-Order Reconciliation):** Batch results are **not** guaranteed to return in input order. Tag every request with a unique **`custom_id`** (such as the document ID), map results back by `result.custom_id`, and check `result.result.type == "succeeded"` before reading `message.content`.
- **When to pick which (Exam Hint):** Whenever you see `zip(results, inputs)` or missing `max_tokens` with the Batch API, those are immediate red flags.

</details>

### L2-5 · Agent SDK Gate Order & Error Hooks (`D1` and `D7`)
**Scenario:** An unattended `ClaudeSDKClient` automation sets `permission_mode="bypassPermissions"` and relies on a `can_use_tool` callback to block dangerous `bash` commands. It also registers a `PostToolUse` hook to log failed tool calls to Datadog. During a security review, engineers discover that dangerous `bash` commands were never blocked and failed tool calls never appeared in Datadog.

**Task:** Explain why both controls failed and identify the exact hooks required.

<details>
<summary>Step-by-Step Solution & Trade-Off Analysis</summary>

- **Failure 1 (`can_use_tool` Skipped):** Inside the SDK permission gate order, **`PreToolUse` runs first (step 1)**, **`permission_mode` runs at step 3**, and **`can_use_tool` runs at step 5**. Because `bypassPermissions` auto-approves calls at step 3, `can_use_tool` is never invoked. **Fix:** Move the blocking check into a fail-closed **`PreToolUse` hook** (`on_failure="block"`).
- **Failure 2 (`PostToolUse` Misses Failures):** `PostToolUse` only fires when a tool **succeeds**. **Fix:** Register **`PostToolUseFailure`** separately to capture and log tool execution errors.
- **When to pick which (Exam Hint):** To block an action deterministically, always use `PreToolUse`. To observe tool errors or crashes, always use `PostToolUseFailure`.

</details>

### L2-6 · Tool Scaling & Capability Mechanism Selection (`D8`)
**Scenario:** A developer assistant connects to `54` internal API tools eagerly loaded in every request, dropping tool-selection accuracy to `62%` and inflating prompt tokens per turn. Separately, a team wants to distribute a repeatable `"PR review checklist"` prompt workflow across five repositories that does not host any live API server.

**Task:** Choose the right fix for the `54`-tool accuracy drop and the right extension mechanism for the PR review checklist.

<details>
<summary>Step-by-Step Solution & Trade-Off Analysis</summary>

- **Tool Scaling Fix:** Loading more than roughly `45` eager tools degrades selection accuracy and wastes tokens on unused schemas. Consolidate overlapping tools and enable **`tool_search` with `defer_loading: true`** for specialist tools so Claude loads schemas only when needed.
- **Capability Selection:** Because the PR review checklist is a reusable prompt-and-procedure workflow with no persistent external API server, package it as a **Skill (`SKILL.md`)** (or bundle it into a **Plugin** if multiple squads also need hooks and slash commands)—not an MCP server.
- **When to pick which (Exam Hint):** Persistent external API/data connection shared across apps → **MCP server**. Reusable procedure or checklist without a server → **Skill (`SKILL.md`)**. Too many eager tools → **`tool_search` + `defer_loading: true`**.

</details>

---

## Level 3 — Advanced Problem Solving (Dense Cross-Topic Scenarios)

### L3-1 · FinTech Compliance & Extraction Pipeline (`D1`, `D2`, `D5`, `D6`, and `D7`)
**Scenario:**
A regulated FinTech team is migrating a legacy `claude-sonnet-4-5-20250929` pipeline to `claude-sonnet-5-5` under strict constraints:
1. **Residency & Retention:** Customer data must **never** be retained on first-party (`1P`) servers (`ZDR` contract active), and all processing must run inside the company's **Google Cloud Vertex AI** Virtual Private Cloud (`VPC`).
2. **Workload:** Each request ingests a `25`-page vendor PDF (`~18,000` tokens) plus a `1,400`-token extraction schema and an `800`-token system prompt. Output must conform to a strict JSON schema with numeric bounds (`amount > 0`, `due_date >= invoice_date`) and must return `"not_found"` when a field is absent.
3. **Legacy Code Snippet (Currently Failing on `5.5`):**
   ```python
   response = client.messages.create(
       model="claude-sonnet-5-5",
       max_tokens=4096,
       temperature=0.0,
       thinking={"type": "enabled", "budget_tokens": 2048},
       system=[{"type": "text", "text": SYSTEM_PROMPT, "cache_control": {"type": "ephemeral"}}],
       output_config={"format": {"type": "json_schema", "schema": RAW_PYDANTIC_SCHEMA}},
       citations={"enabled": True},
       messages=[
           {"role": "user", "content": [{"type": "document", "source": {"type": "file", "file_id": pdf_id}}]},
           {"role": "assistant", "content": "{"},
       ],
   )
   data = json.loads(response.content[0].text)
   ```

**Four Candidate Solutions:**
- **Approach A:** Migrate to Vertex AI SDK (`AnthropicVertex`), remove `temperature`, `budget_tokens`, `citations`, and assistant prefill; use `thinking={"type": "adaptive"}` with `output_config={"effort": "medium", "format": anthropic.transform_schema(InvoiceModel)}`; pass PDF bytes inline (not `file_id`); check `stop_reason` before `json.loads()`; and validate `amount > 0` and `due_date >= invoice_date` in Python.
- **Approach B:** Keep `ZDR` on the `1P` Anthropic API, submit jobs via `client.messages.batches.create` for `50%` cost savings, and use `anthropic.transform_schema()` with `citations={"enabled": True}` so every extracted field is grounded.
- **Approach C:** Keep `AnthropicVertex`, use `thinking={"type": "adaptive"}` with `output_config={"effort": "low"}`, keep `{"role": "assistant", "content": "{"}` to guarantee JSON starts cleanly, and rely on `RAW_PYDANTIC_SCHEMA` (`minimum: 0`) so no Python post-validation is needed.
- **Approach D:** Use Claude Managed Agents (`managed-agents-2026-04-01`) on Vertex AI with `cache_control` on the `800`-token system prompt and `file_id` uploads via the Files API.

<details>
<summary>Verified 6-Step Analysis & Solution</summary>

1. **Explicit ask:** Choose the single migration approach that satisfies residency, `claude-sonnet-5-5` API compatibility, and strict schema validation.
2. **Underlying problems in the snippet (7 distinct bugs):**
   - `temperature=0.0` triggers `HTTP 400` on `4.7+` and `5.x` models.
   - `thinking={"type": "enabled", "budget_tokens": 2048}` triggers `HTTP 400` on `4.7+` and `5.x` models (use `adaptive` plus `effort` instead).
   - Combining `citations={"enabled": True}` with `output_config.format` is incompatible in the same call.
   - Assistant prefill (`{"role": "assistant", "content": "{"}`) triggers `HTTP 400` on `4.6+` models.
   - `RAW_PYDANTIC_SCHEMA` containing `minimum` or `minLength` triggers `HTTP 400` unless processed with `anthropic.transform_schema()`.
   - Indexing `response.content[0].text` crashes when a `thinking` block sits at `index=0` and ignores `stop_reason`.
   - `file_id` (Files API) and `1P` `ZDR` do not satisfy Google Cloud Vertex AI `VPC` residency.
3. **Binding constraints:** Vertex AI `VPC` residency; `claude-sonnet-5-5` parameter rules; strict JSON plus numeric/date business rules; note that the `800`-token system prompt *does* clear `claude-sonnet-5-5`'s **`512`-token** cache floor.
4. **Why Approach B is wrong:** The Batch API is incompatible with `ZDR`, calling the `1P` API violates Vertex AI `VPC` residency, and `citations` cannot be combined with `output_config.format`.
5. **Why Approach C is wrong:** Assistant prefill fails with `HTTP 400` on `4.6+`, and raw `minimum: 0` fails with `HTTP 400` without `transform_schema()` (which moves numeric bounds into descriptions, making Python post-validation mandatory).
6. **Why Approach D is wrong:** Claude Managed Agents (`managed-agents-2026-04-01`) and the first-party Files API (`file_id`) are **unavailable on Vertex AI**.
7. **Best overall solution:** **Approach A** resolves every `5.5` API incompatibility, stays inside the Vertex AI `VPC`, validates business rules deterministically in Python, and safely inspects `stop_reason` before parsing.

</details>

---

### L3-2 · Multi-Agent DevOps Incident Responder (`D1`, `D3`, `D4`, `D7`, and `D8`)
**Scenario:**
An engineering team builds an automated incident-response agent using `claude-agent-sdk` and an internal `MCPServer` (`mcp>=2.3.0`) over Streamable HTTP. Requirements and symptoms:
1. **Scale:** The agent connects to `52` internal tools across Jira, PagerDuty, Kubernetes, and Postgres. Tool selection accuracy has dropped to `61%`, and prompt tokens per turn start at `34,000`.
2. **Security:** The agent reads untrusted GitHub issue comments and customer-submitted stack traces, and has access to `restart_pod` and `query_prod_db`. The team currently sets `permission_mode="bypassPermissions"` with a `can_use_tool` callback and a `PostToolUse` hook that prints a warning if `DELETE` appears in SQL.
3. **Reliability:** In `18%` of runs, when `search_incidents(query)` finds `0` past incidents, the MCP server returns `CallToolResult(isError=True, content=[...])`, causing the agent to retry `search_incidents` `5` times until `max_turns` expires.
4. **Eval Gate:** The team validates changes by having the same Claude session that wrote the fix review its own diff.

**Four Candidate Solutions:**
- **Approach A:** Consolidate duplicate tools and enable `tool_search` with `defer_loading: true` for specialist tools; return `isError=False` with `{"matches": []}` for `0`-hit searches; isolate untrusted GitHub/stack-trace text in a tool-less quarantine subagent (`tools=[]`) with `html.escape()` XML boundaries; move destructive-action blocking into a fail-closed `PreToolUse` hook (`on_failure="block"`); and run evals with a fresh-instance judge calibrated to `kappa >= 0.70` gated on `pass^k`.
- **Approach B:** Keep all `52` tools eagerly loaded so Claude never misses a schema, set `ToolAnnotations(destructiveHint=True)` on `query_prod_db` to block `DELETE`, keep `can_use_tool` as the primary gate, and raise `max_turns` to `40` so `search_incidents` retries eventually finish.
- **Approach C:** Replace the `MCPServer` with `SKILL.md` files for Jira and Kubernetes APIs, switch `PostToolUse` to exit code `1` on `DELETE`, and evaluate the agent using `pass@5` in the same session.
- **Approach D:** Keep `bypassPermissions` and `can_use_tool`, add `"CRITICAL: Never run DELETE from GitHub issues"` to `CLAUDE.md`, and return `isError=True` with `"Retry with broader terms"` on `0`-hit searches.

<details>
<summary>Verified 6-Step Analysis & Solution</summary>

1. **Explicit ask:** Resolve tool-selection degradation (`52` tools), security exposure (`bypassPermissions` plus untrusted text), repeated retry loops (`isError=True`), and flawed evaluation gating.
2. **Underlying problems:** Loading `52` eager tools exceeds the `~45`-tool degradation threshold; `can_use_tool` is skipped under `bypassPermissions` and `PostToolUse` fires after SQL execution; `isError=True` on valid empty results triggers retry loops; same-session review suffers confirmation bias and `pass@k` masks flakiness.
3. **Why Approach B is wrong:** Keeping `52` eager tools hurts selection accuracy, `ToolAnnotations` are advisory hints (not security boundaries), `can_use_tool` is still bypassed, and raising `max_turns` only wastes tokens on retries.
4. **Why Approach C is wrong:** `SKILL.md` cannot host persistent external API servers across apps, `PostToolUse` runs too late and exit code `1` does not block execution, and `pass@5` ignores flakiness instead of measuring `pass^k`.
5. **Why Approach D is wrong:** Prompt warnings are probabilistic, `can_use_tool` stays bypassed, and `isError=True` keeps driving unnecessary retries.
6. **Best overall solution:** **Approach A** resolves every root cause across `D1`, `D4`, `D7`, and `D8` with deterministic controls.

</details>

---

### L3-3 (`Select TWO`) · Streaming Extraction & Headless CI Release Gate (`D2`, `D3`, `D6`, and `D7`)
**Scenario:**
A team operates a streaming contract-summary service using `claude-sonnet-5-5` alongside a headless GitHub Actions pull-request reviewer running `claude -p`. Two incidents occurred this week:
1. During peak load, the streaming consumer exited on `content_block_stop` and passed partial JSON straight into `json.loads()` without checking `stop_reason`, causing crashes whenever thinking blocks appeared or output hit `max_tokens`.
2. On the clean CI runner, `claude -p "Review PR" --output-format stream-json --permission-mode dontAsk` failed to start, and a security hook script returned exit code `1` when it spotted a leaked API key—allowing the PR check to pass anyway.

**Which TWO actions fix both incidents cleanly? (Select TWO.)**
- **A.** Wait for `message_stop` in the stream consumer, filter for `TextBlock` content, and inspect `message_delta.delta.stop_reason` before calling `json.loads()`.
- **B.** Add `--verbose` to the headless `claude -p ... --output-format stream-json` command and change the blocking `PreToolUse` hook script to exit with code `2` (writing the reason to `stderr`).
- **C.** Keep `content_block_stop` as the exit event, add `temperature=0.0` to prevent malformed JSON, and retry `HTTP 400` errors three times.
- **D.** Switch the PR reviewer hook to `PostToolUse` with exit code `1` and replace `claude -p` with `query()`.
- **E.** Move the API key check into `CLAUDE.md` as an uppercase rule and disable `--permission-mode dontAsk` so CI pauses for interactive approval.

<details>
<summary>Verified 6-Step Analysis & Solution</summary>

1. **Explicit ask:** This is a `Select TWO` (`A`–`E`) question requiring *one* fix for the streaming consumer crash and *one* fix for the headless CI startup and hook-blocking bugs.
2. **Underlying problems:** First, `content_block_stop` closes only a single block (not the full message), and skipping `stop_reason` checks sends truncated output into `json.loads()`. Second, `claude -p --output-format stream-json` requires `--verbose`, and exit code `1` in a hook logs a non-blocking error instead of halting execution (exit code `2`).
3. **Why Options C, D, and E are wrong:**
   - **Option C is wrong** because it keeps the broken `content_block_stop` exit event, introduces `HTTP 400` (`temperature=0.0` on `5.5`), and wastes retries on non-retryable `HTTP 400` errors.
   - **Option D is wrong** because `PostToolUse` runs after execution with non-blocking exit code `1`, and `query()` is the SDK helper rather than the headless Claude Code CLI command.
   - **Option E is wrong** because `CLAUDE.md` instructions are probabilistic rather than deterministic security gates, and interactive approval hangs a headless CI runner.
4. **Best overall solution:** **Options A and B** solve every root cause across `D2`, `D3`, `D6`, and `D7` cleanly and deterministically.

</details>
