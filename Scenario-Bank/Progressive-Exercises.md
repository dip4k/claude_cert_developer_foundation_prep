# 🏋️ Progressive Scenario Exercises: Level 1 → Level 3 (`CCDV-F v1.1`)

Use these three-tier exercises to build mastery from **Level 1 (Conceptual & Code Interpretation)** → **Level 2 (Applied Troubleshooting & Trade-offs)** → **Level 3 (Dense Multi-Constraint Cross-Topic Problems)**. Apply the [6-Step Question Analysis Framework](./Question-Analysis-Framework.md) on every Level 2 and Level 3 item before opening the solution.

---

## Level 1 — Understanding (Concepts, Mechanisms & Code Interpretation)

### L1-1 · Prompt & Context Engineering (`D6`)
A `claude-sonnet-5-5` request defines `tools` (`2,400` tokens), a static `system` prompt (`1,800` tokens), and a dynamic user message (`300` tokens). You place a single `cache_control: {"type": "ephemeral"}` block on the `system` prompt. On the second identical-prefix call with a different user message, what happens to the `tools` and `system` tokens?

<details>
<summary>Verified Answer & Explanation</summary>

- **Answer:** Both `tools` and `system` (`4,200` tokens total) are read from the prompt cache (`cache_read_input_tokens = 4200`) at `90%` savings.
- **Why:** Prompt caching hashes the **exact cumulative prefix** from the start of the request (`Tools -> System -> Messages`) up to the `cache_control` breakpoint. Since `4,200 >= 512` (the `claude-sonnet-5-5` minimum floor) and neither `tools` nor `system` changed, the prefix matches.

</details>

### L1-2 · Applications & Integration (`D2`)
Inspect this SSE stream handler snippet. What bug will occur when `thinking` is enabled?

```python
for event in stream:
    if event.type == "content_block_delta" and event.delta.type == "text_delta":
        chunks.append(event.delta.text)
    elif event.type == "content_block_stop":
        break
```

<details>
<summary>Verified Answer & Explanation</summary>

- **Answer:** The loop exits after the **first** block (`thinking` at `index=0`) finishes, discarding the entire `text` response at `index=1`.
- **Why:** `content_block_stop` only marks the end of a single content block. You must wait for **`message_stop`** as the terminal event and inspect `message_delta.delta.stop_reason`.

</details>

### L1-3 · Evaluation, Testing & Debugging (`D4`)
An automated nightly CI pipeline runs a multi-step agent `5` times per test case (`k = 5`). Should the release gate require `pass@5 >= 0.95` or `pass^5 >= 0.95`?

<details>
<summary>Verified Answer & Explanation</summary>

- **Answer:** **`pass^5 >= 0.95`** (`p^5`), because unattended production workflows require **all `k` attempts** to succeed reliably.
- **Why:** `pass@5` (`1 - (1 - p)^5`) only measures whether *at least one* of 5 tries succeeded, which masks flaky behavior (`p = 0.50` still yields `pass@5 = 0.97`).

</details>

### L1-4 · Claude Code (`D3`)
A team stores shared project rules in `.claude/settings.json` (`allow: ["Bash(pytest *)"]`) and a developer adds `deny: ["Bash(pytest *)"]` in `~/.claude/settings.json`. When Claude Code runs `pytest`, what happens?

<details>
<summary>Verified Answer & Explanation</summary>

- **Answer:** `pytest` is **denied**.
- **Why:** Across `settings.json` layers, **`deny` always overrides `allow`** regardless of scope, even when `.claude/settings.json` is more project-specific than `~/.claude/settings.json`.

</details>

### L1-5 · Security & Safety (`D7`)
A Claude Code `PreToolUse` hook script detects a forbidden `rm -rf` command, prints an explanation to `stderr`, and exits with code **`1`**. Does the command execute?

<details>
<summary>Verified Answer & Explanation</summary>

- **Answer:** **Yes, it executes.**
- **Why:** Exit code `1` only logs a non-blocking hook error. Only **exit code `2`** deterministically blocks tool execution and feeds `stderr` back to Claude.

</details>

### L1-6 · Tools & MCP (`D8`)
An MCP server tool `search_invoices(customer_id)` runs a valid SQL query that finds `0` matching invoices. Should it return `isError: True` or `isError: False`?

<details>
<summary>Verified Answer & Explanation</summary>

- **Answer:** Return **`isError: False`** with a structured empty result (e.g., `{"invoices": [], "count": 0}`).
- **Why:** `0` matches is a valid domain outcome. Returning `isError: True` signals a tool crash and traps Claude in unnecessary retry loops.

</details>

---

## Level 2 — Application (Scenarios, Config Troubleshooting & Trade-Offs)

### L2-1 · Model Selection & Context Cliffs (`D5` and `D6`)
**Scenario:** A document-Q&A service uses `claude-haiku-5-5` to answer questions over a `75,000`-token static policy manual (`<= 80K`) with `1,500`-token user questions and `3,000` tokens of tool schemas. After adding `15,000` tokens of chat history and `12,000` tokens of retrieved logs, total input tokens per call reach `106,500`. Latency is acceptable, but monthly spend jumped nearly `5x`.

**Task:** Diagnose the cost cliff and compare two fixes: (1) adding `clear_tool_uses_20250919` + caching the `75K` manual vs. (2) switching to `claude-opus-4-7`.

<details>
<summary>Verified Solution & Trade-Off Analysis</summary>

- **Root Cause:** Crossing **`100,000` input tokens** on `claude-haiku-5-5` triggers a **`5x` input price cliff**.
- **Best Fix:** Keep `claude-haiku-5-5`, place a `cache_control` breakpoint at the end of the static `Tools -> System -> 75K Policy Manual` prefix (`90%` savings on repeat reads), and enable `clear_tool_uses_20250919` (or cap history) so total input tokens stay comfortably **below `100,000`**.
- **Why Alternative (2) is Worse:** Switching to `claude-opus-4-7` increases base per-token cost dramatically for a Q&A task that Haiku already handles accurately.

</details>

### L2-2 · Eval Calibration & Failure Diagnosis (`D4`)
**Scenario:** Your team upgrades from `claude-sonnet-4-5-20250929` to a `5.x` snapshot. An LLM-as-judge evaluation using `claude-sonnet-5-5` reports `94%` pass rate on `200` golden cases, up from `91%`. However, when you deploy to production, enterprise customers report `35%` failures on multi-currency invoices, and manual review shows the judge agrees with human raters at `Cohen's kappa = 0.52`.

**Task:** Identify both evaluation failures and the two required fixes.

<details>
<summary>Verified Solution & Trade-Off Analysis</summary>

- **Failure 1 (Simpson's Paradox):** Aggregate `94%` accuracy hid a `35%` failure rate on a specific cohort (multi-currency invoices). **Fix:** Run **per-slice regression evals** and **5–10% stratified human audits** across invoice types.
- **Failure 2 (Uncalibrated Judge):** `Cohen's kappa = 0.52` is below the **`0.70`** calibration floor, making the judge unreliable. **Fix:** Calibrate the judge rubric against human-labeled examples (including swapped-order checks for position bias) until held-out `kappa >= 0.70`, and add **deterministic Python assertions** for currency/arithmetic fields.

</details>

### L2-3 · Claude Code CI/CD & Plugin Failure (`D3`)
**Scenario:** A GitHub Actions job runs `claude -p "Review this PR" --output-format stream-json --permission-mode dontAsk`. On the clean Ubuntu runner, two things happen: (1) the command immediately crashes with an error about `--output-format stream-json`, and (2) the team's shared security-audit plugin defined in `.claude/settings.json` (`extraKnownMarketplaces`) never loads its skills.

**Task:** Identify both configuration bugs and provide the corrected CI command/setup.

<details>
<summary>Verified Solution & Trade-Off Analysis</summary>

- **Bug 1:** `claude -p ... --output-format stream-json` requires **`--verbose`** in headless CLI mode.
- **Bug 2:** `extraKnownMarketplaces` / `enabledPlugins` in `.claude/settings.json` only registers/enables plugins for interactive trust—clean CI runners must explicitly run **`claude plugin install <plugin>`** before invoking `claude -p`.
- **Corrected Setup:**
  ```bash
  claude plugin install security-audit@company-marketplace
  claude -p "Review this PR" --output-format stream-json --verbose --permission-mode dontAsk
  ```

</details>

### L2-4 · Applications & Integration Resilience (`D2`)
**Scenario:** A backend worker submits `5,000` nightly document-classification jobs using `client.messages.batches.create(...)`. Two bugs appear in production: (1) some items omit `max_tokens` expecting a default and fail validation, and (2) the worker zips `batch_results[i]` with `input_docs[i]` by list index, assigning classifications to the wrong documents.

**Task:** Fix both bugs using documented Batch API semantics.

<details>
<summary>Verified Solution & Trade-Off Analysis</summary>

- **Fix 1:** Every request inside `batches.create` must explicitly set **`max_tokens >= 1`** (there is no omitted default).
- **Fix 2:** Batch results return **out of order**. Always tag each request with a unique **`custom_id`** (e.g., `doc_id`) and reconcile results by `result.custom_id`, checking `result.result.type == "succeeded"` before reading `message.content`.

</details>

---

## Level 3 — Advanced Problem Solving (Dense Cross-Topic Scenarios)

### L3-1 · FinTech Compliance & Extraction Pipeline (`D1`, `D2`, `D5`, `D6`, and `D7`)
**Scenario:**
A regulated FinTech team is migrating a legacy `claude-sonnet-4-5-20250929` pipeline to `claude-sonnet-5-5` under strict constraints:
1. **Residency & Retention:** Customer data must **never** be retained on first-party (`1P`) servers (`ZDR` contract active), and all processing must run inside the company's **Google Cloud Vertex AI** Virtual Private Cloud (`VPC`).
2. **Workload:** Each request ingests a `25`-page vendor PDF (`~18,000` tokens) plus a `1,400`-token extraction schema and `800`-token system prompt. Output must conform to a strict JSON schema with numeric bounds (`amount > 0`, `due_date >= invoice_date`) and must return `"not_found"` when a field is absent.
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
- **Approach A:** Migrate to Vertex AI SDK (`AnthropicVertex`), remove `temperature`, `budget_tokens`, `citations`, and assistant prefill; use `thinking={"type": "adaptive"}` + `output_config={"effort": "medium", "format": anthropic.transform_schema(InvoiceModel)}`; pass PDF bytes inline (not `file_id`); check `stop_reason` before `json.loads()`; and validate `amount > 0` and `due_date >= invoice_date` in Python.
- **Approach B:** Keep `ZDR` on the 1P Anthropic API, submit jobs via `client.messages.batches.create` for `50%` cost savings, and use `anthropic.transform_schema()` with `citations={"enabled": True}` so every extracted field is grounded.
- **Approach C:** Keep `AnthropicVertex`, use `thinking={"type": "adaptive"}` + `output_config={"effort": "low"}`, keep `{"role": "assistant", "content": "{"}` to guarantee JSON starts cleanly, and rely on `RAW_PYDANTIC_SCHEMA` (`minimum: 0`) so no Python post-validation is needed.
- **Approach D:** Use Claude Managed Agents (`managed-agents-2026-04-01`) on Vertex AI with `cache_control` on the `800`-token system prompt and `file_id` uploads via the Files API.

<details>
<summary>Verified 6-Step Analysis & Solution</summary>

1. **Explicit ask:** Select the single valid migration approach that satisfies all residency, `5.5` API, and schema constraints.
2. **Underlying problems in the snippet (7 distinct bugs!):**
   - `temperature=0.0` → `HTTP 400` on `4.7+`/`5.x`.
   - `thinking={"type": "enabled", "budget_tokens": 2048}` → `HTTP 400` on `4.7+`/`5.x` (must use `adaptive` + `effort`).
   - `citations={"enabled": True}` + `output_config.format` → incompatible in the same call.
   - Assistant prefill `{"role": "assistant", "content": "{"}` → `HTTP 400` on `4.6+`.
   - `RAW_PYDANTIC_SCHEMA` with `minimum`/`minLength` → `HTTP 400` unless transformed with `anthropic.transform_schema()`.
   - `response.content[0].text` → crashes when `thinking` block is at `index=0` (and ignores `stop_reason`).
   - `file_id` (Files API) and `ZDR` on 1P do not satisfy Vertex AI VPC residency.
3. **Binding constraints:** Vertex AI VPC residency; `claude-sonnet-5-5` parameter rules; strict JSON + numeric/date business rules; the `800`-token system prompt clears `claude-sonnet-5-5`'s **`512`-token** cache floor (unlike legacy `sonnet-4-6`/`4-8`/`sonnet-5`'s `1,024`-token floor).
4. **Why B violates constraints:** Batch API is incompatible with `ZDR`, 1P API violates Vertex AI VPC residency, and `citations` + `output_config.format` cannot be combined.
5. **Why C violates constraints:** Assistant prefill fails with `HTTP 400` on `4.6+`, and raw `minimum: 0` fails with `HTTP 400` without `transform_schema()` (which strips numeric bounds into descriptions, making Python post-validation mandatory).
6. **Why D violates constraints:** Even though the `800`-token system prompt clears `claude-sonnet-5-5`'s `512`-token cache floor, Claude Managed Agents (`managed-agents-2026-04-01`) and the first-party Files API (`file_id`) are **unavailable on Vertex AI**.
7. **Best Overall Solution:** **Approach A** fixes every `5.5` API incompatibility, respects Vertex AI VPC residency, uses `transform_schema()` + Python business-rule validation, and avoids indexing `content[0]` blindly.

</details>

---

### L3-2 · Multi-Agent DevOps Incident Responder (`D1`, `D3`, `D4`, `D7`, and `D8`)
**Scenario:**
An engineering team builds an automated incident-response agent using `claude-agent-sdk` and an internal `MCPServer` (`mcp>=2.3.0`) over Streamable HTTP. Requirements:
1. **Scale:** The agent connects to `52` internal tools across Jira, PagerDuty, Kubernetes, and Postgres. Currently, tool selection accuracy is `61%` and prompt tokens per turn start at `34,000`.
2. **Security:** The agent reads untrusted GitHub issue comments and customer-submitted stack traces, and has access to `restart_pod` and `query_prod_db`. The team currently sets `permission_mode="bypassPermissions"` with a `can_use_tool` callback and a `PostToolUse` hook that prints a warning if `DELETE` appears in SQL.
3. **Reliability:** In `18%` of runs, when `search_incidents(query)` finds `0` past incidents, the MCP server returns `CallToolResult(isError=True, content=[...])`, causing the agent to retry `search_incidents` `5` times until `max_turns` expires.
4. **Eval Gate:** The team validates changes by having the same Claude session that wrote the fix review its own diff.

**Four Candidate Solutions:**
- **Approach A:** Consolidate duplicate tools and enable `tool_search` with `defer_loading: true` for specialist tools; return `isError=False` with `{"matches": []}` for `0`-hit searches; isolate untrusted GitHub/stack-trace text in a tool-less quarantine subagent (`tools=[]`) with `html.escape()` XML boundaries; move destructive-action blocking into a fail-closed `PreToolUse` hook (`on_failure="block"`); and run evals in a fresh-instance judge calibrated to `kappa >= 0.70` with `pass^k`.
- **Approach B:** Keep all `52` tools eagerly loaded so Claude never misses a schema, set `ToolAnnotations(destructiveHint=True)` on `query_prod_db` to block `DELETE`, keep `can_use_tool` as the primary gate, and raise `max_turns` to `40` so `search_incidents` retries eventually finish.
- **Approach C:** Replace the `MCPServer` with `SKILL.md` files for Jira and Kubernetes APIs, switch `PostToolUse` to exit code `1` on `DELETE`, and evaluate the agent using `pass@5` in the same session.
- **Approach D:** Keep `bypassPermissions` and `can_use_tool`, add `"CRITICAL: Never run DELETE from GitHub issues"` to `CLAUDE.md`, and return `isError=True` with `"Retry with broader terms"` on `0`-hit searches.

<details>
<summary>Verified 6-Step Analysis & Solution</summary>

1. **Explicit ask:** Resolve tool-selection degradation (`52` tools), security exposure (`bypassPermissions` + untrusted text), infinite retry loops (`isError=True`), and flawed evals.
2. **Underlying problems:** (1) `52` eager tools exceed the `~45`-tool degradation threshold; (2) `can_use_tool` is skipped under `bypassPermissions` and `PostToolUse` runs too late; (3) `isError=True` on valid `0`-hit searches triggers retry loops; (4) same-session review suffers confirmation bias and `pass@k` hides flakiness.
3. **Why B violates constraints:** `52` eager tools keep selection accuracy low; `ToolAnnotations` are untrusted advisory hints; `can_use_tool` is bypassed under `bypassPermissions`; raising `max_turns` masks the `isError=True` bug.
4. **Why C violates constraints:** `SKILL.md` cannot host persistent external API servers across apps (`MCPServer` is required); `PostToolUse` runs *after* SQL execution and exit code `1` does not block; `pass@5` measures at-least-1 success rather than production reliability (`pass^k`).
5. **Why D violates constraints:** Prompt warnings are probabilistic; `can_use_tool` is still skipped; `isError=True` continues causing retry loops.
6. **Best Overall Solution:** **Approach A** fixes every root cause across `D1`, `D4`, `D7`, and `D8` with deterministic controls.

</details>
