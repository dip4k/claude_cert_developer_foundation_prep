# 📖 Technical Terminology Glossary, Checklists & Common Mistakes (`CCDV-F v1.1`)

Use this concise reference for rapid knowledge reinforcement across all eight `CCDV-F` domains. For side-by-side architectural trade-offs, see [Comparison-Matrices.md](../Cheat-Sheets/Comparison-Matrices.md); for syntax and numeric thresholds, see [Quick-Reference.md](../Cheat-Sheets/Quick-Reference.md).

---

## 1. Technical Terminology Glossary

### A–C
- **Adaptive Thinking (`thinking={"type": "adaptive"}`):** The required thinking configuration on Claude `4.7+` and `5.x` models, paired with `output_config={"effort": ...}` (`claude-sonnet-5-5` defaults to `"high"`). Legacy manual `budget_tokens` and `thinking={"type": "disabled"}` (on `Opus 5.5`/`Sonnet 5.5`) return `HTTP 400`.
- **Assistant Prefill:** Seeding the final message in `messages` with `{"role": "assistant", "content": ...}` to force an output prefix. Rejected with `HTTP 400` on Claude `4.6+` and `5.x` models; use `output_config.format` instead.
- **Batch API (`client.messages.batches.create`):** Asynchronous endpoint that processes independent requests within `24` hours at `50%` token cost. Results return out of order (reconcile by `custom_id`), every item requires `max_tokens >= 1`, and it is incompatible with Zero Data Retention (`ZDR`).
- **`bypassPermissions`:** A Claude Code / Agent SDK permission mode that skips interactive tool prompts. Because it runs at step 3 of the 5-step permission order, it skips `can_use_tool` (step 5); mandatory invariants must live in `PreToolUse` hooks (step 1).
- **Cache Breakpoint (`cache_control`):** A marker (`{"type": "ephemeral"}` or `{"type": "ephemeral", "ttl": "1h"}`) up to `4` per request within the `20`-block lookback limit, ordered `Tools -> System -> Messages`. Non-increasing TTL order (`1h` before `5m`) is required; mixing automatic and explicit TTLs on the same prefix causes `HTTP 400`.
- **Cache Prefix Floor:** The minimum token length required before a `cache_control` breakpoint activates: `512` tokens (`5.2`/`5.5`), `1,024` tokens (`sonnet-4-6`/`4-8`/`sonnet-5`), `2,048` tokens (`opus-4-7`), and `4,096` tokens (`opus-4-5`/`4-6`/`haiku-4-5`).
- **`CLAUDE.md` Hierarchy:** Instruction files loaded across enterprise, user (`~/.claude/CLAUDE.md`), project (`./CLAUDE.md`), and local levels by **concatenation** (unlike `settings.json`, where scalar keys override by precedence and list keys `permissions.allow`/`deny`/`ask` merge across files with `deny > ask > allow`).
- **`claude --teleport`:** Claude Code command that hands an active cloud session off to your local terminal.
- **`clear_thinking_20251015` & `clear_tool_uses_20250919`:** Server-side context-management edits under `betas=["context-management-2025-06-27"]`. When both are present in `edits`, `clear_thinking_20251015` must appear **first**; clearing invalidates prompt caches at the clearing point.
- **`Cohen's kappa` ($\kappa$):** Inter-rater agreement metric used to calibrate an LLM-as-judge against human-labeled golden data. Require held-out $\kappa \ge 0.70$ (and track imbalanced failure catch rate) before trusting automated judge scores.
- **`compact_20260904`:** Server-side context compaction edit compatible with `context-management-2025-06-27`. Custom `instructions` **replace** the default prompt (forbid tool calls) and emit `stop_reason == "compaction"`. Do **not** confuse with `compact-2026-01-12`, which returns `HTTP 400` when paired with `clear_tool_uses_20250919`.
- **`container_upload`:** The content block type required when passing `.csv` files for arithmetic or code-execution analysis (as opposed to `document` blocks, which accept PDF and plain text only).
- **Context Rot:** Progressive degradation in instruction following and recall as stale tool outputs, superseded file reads, and irrelevant turns accumulate in a long session.

### D–M
- **`defer_loading` & `tool_search`:** Pattern for scaling catalogs at **`>= 10` tools or `10,000` tokens** of definitions (selection accuracy drops sharply past `30–50` tools) by deferring specialist schemas until `tool_search` loads them on demand.
- **`disable-model-invocation: true`:** `SKILL.md` frontmatter flag preventing Claude from invoking a side-effecting skill autonomously so it runs only when a human types `/command`.
- **`dontAsk`:** Headless-safe Claude Code permission mode that automatically denies any tool not explicitly allowlisted in `settings.json` or `--allowedTools`.
- **`enforced_spend_limit_reached` (`EnforcedSpendLimitReachedError`):** A `HTTP 429` error subtype indicating a hard billing cap has been reached. **Subclasses `RateLimitError`**—catch it **first** and **never** retry it.
- **`Entry -> Reach -> Exit`:** Threat-modeling exposure triangle for agentic tools covering untrusted input ingestion (`Entry`), accessible data/tools (`Reach`), and outbound exfiltration channels (`Exit`).
- **Files API (`file_id`):** Anthropic 1P file-upload mechanism (**GA via `client.files.upload()`**; legacy `files-api-2025-04-14` returns legacy shapes). Unavailable on Microsoft Foundry (`HTTP 400`) and excluded from `ZDR`; always map client document IDs to `file_id` server-side to prevent Insecure Direct Object Reference (`IDOR`) bugs.
- **`hookSpecificOutput`:** Required return structure for `PreToolUse` hooks (`permissionDecision`: `deny > defer > ask > allow`; `"allow"` cannot override Step 2 `deny`). Swallowing exceptions into `{}` defeats `on_failure="block"`. Returning `Stop`'s `{"decision": "block"}` shape from `PreToolUse` is invalid.
- **`inference_geo: "us"`:** Request parameter (`4.6+`, `1.1x` multiplier) pinning inference to US regions.
- **`input_json_delta`:** Streaming Server-Sent Events (`SSE`) delta containing partial JSON fragments of a tool's `input` arguments. Buffer per block index until `content_block_stop` before calling `json.loads()`.
- **`isError` vs. `is_error`:** Model Context Protocol (`MCP`) `CallToolResult` uses camelCase `isError`, whereas Messages API `tool_result` blocks use snake_case `is_error`. Valid `0`-hit searches must return `false`, not `true`.
- **MCP Connector (`mcp_servers` + `mcp_toolset`):** Messages API server-side MCP integration supporting **tools only** over public `https://`.
- **`MCPServer`:** Modern Python MCP server class (`from mcp.server import MCPServer` in `mcp>=2.3.0`), replacing legacy `FastMCP`. On `stdio` transport, `stdout` is reserved for JSON-RPC—log diagnostics to `stderr`. Stateless Streamable HTTP (`2026-07-28`) must never forward the user's MCP OAuth token downstream.
- **`message_stop`:** The **only** terminal SSE event in a Messages API stream (`content_block_stop` only ends a single content block).
- **`<plugin-name>--v<version>`:** Required Git tag format for Claude Code plugin semver dependency resolution (generated via `claude plugin tag`); bare `v2.1.6` tags are ignored.

### O–Z
- **`Outcome` vs. `Transcript` Grading:** `Outcome` grading verifies the final database, file, or API state (preferred when multiple valid tool paths exist); `Transcript` grading checks exact intermediate step ordering.
- **`output_config.format`:** Native structured-output parameter enforcing a JSON schema. Incompatible with `citations={"enabled": True}`; use `anthropic.transform_schema()` to strip unsupported constraints like `minimum` into descriptions, then validate bounds in Python.
- **`pass@k` vs. `pass^k`:** `pass@k` ($1 - (1 - p)^k$) measures whether at least one of $k$ attempts succeeds; `pass^k` ($p^k$) measures whether **all** $k$ attempts succeed (required for unattended production automation).
- **`pause_turn`:** A `stop_reason` indicating a server-side tool loop paused; replay the assistant turn unchanged to continue.
- **`permission_denials`:** JSON array emitted by headless `claude -p` even when it exits `0`; always inspect it in CI alongside `mcp_server_errors`.
- **Quarantine Subagent (`tools=[]`):** An isolated subagent with zero tools that processes untrusted external text (escaped with `html.escape()`) before passing sanitized summaries to a privileged parent agent.
- **`reasoning_extraction`:** `stop_details.category` refusal subtype indicating an attempt to extract hidden reasoning. Never route to fallback—fix the prompt.
- **`ResultMessage`:** The terminal message emitted at the end of a `claude-agent-sdk` run, carrying `subtype` (`success`, `error_max_turns`, `error_max_budget_usd`).
- **`schema_enforcement_failed`:** A `stop_reason` on Claude `5.6` models returned with `HTTP 200` (and billed tokens) when schema enforcement fails at runtime. Always check `stop_reason` before parsing JSON.
- **`search_result_location`:** Citation block emitted for search-result documents (citations are all-or-none per turn—guard with `if "NOT_FOUND" in answer or not citations:`).
- **`server-side-fallback-2026-07-01` (`fallbacks`):** Server-side retry feature that triggers **only** on safety `refusal`, never on `529`/`429`.
- **Simpson's Paradox:** A failure pattern where a high aggregate eval score (e.g., `96%`) hides severe failure rates on a smaller slice or cohort. Prevent with per-slice evals and `5–10%` stratified human audits.
- **Server-Side Request Forgery (`SSRF`):** Vulnerability where an agent or tool fetches internal metadata or private network addresses (such as `169.254.169.254` or loopback IPs). Block private/link-local ranges before making outbound requests.
- **`ToolAnnotations`:** Advisory hints (`readOnlyHint`, `destructiveHint`) on MCP tools for UI and agent guidance; never a security boundary.
- **`url_missing_type`:** Error inside `system/init`'s `mcp_server_errors` when a remote HTTP entry in `.mcp.json` omits `"type": "http"`. Assert `mcp_server_errors` is empty in CI because `claude -p` can still exit `0`.
- **Workload Identity Federation (`WIF`):** Keyless authentication mechanism for cloud workloads; note an exported `ANTHROPIC_API_KEY` **overrides** WIF credentials.
- **`x-should-retry`:** HTTP response header indicating whether a failed request is safe to retry (`false` must never be retried).

---

## 2. Consolidated Troubleshooting Checklists

### Checklist A: `0%` Prompt Cache Hits or Unexpected Cost Spikes
1. Verify section order is strictly **`Tools -> System -> Messages`**.
2. Confirm no dynamic data (timestamps, UUIDs, per-request user text) appears *before* the `cache_control` breakpoint, and that breakpoints sit within the **`20`-block lookback limit**.
3. Run `client.messages.count_tokens(...)` to verify the prefix meets the model's minimum token floor (`512` / `1,024` / `2,048` / `4,096`).
4. Check `thinking` and `output_config.effort`—changing `effort` or running `clear_thinking_20251015` without `keep` invalidates downstream caches.
5. Verify TTL ordering is non-increasing (`1h` blocks before `5m` blocks) with no automatic/explicit TTL clash.
6. Check if `claude-haiku-5-5` crossed **`100,000` input tokens** (`5x` price cliff).

### Checklist B: Streaming, Structured Output & API Errors
1. Confirm your SSE consumer waits for **`message_stop`** (not `content_block_stop`) before finalizing output.
2. Buffer `input_json_delta` chunks per `index` until `content_block_stop` before parsing tool arguments.
3. Inspect `stop_reason` and `stop_details` before `json.loads()`: handle `max_tokens`, `refusal` (never route `reasoning_extraction` to fallback), `compaction`, `pause_turn`, and `5.6` `schema_enforcement_failed` explicitly.
4. On `HTTP 400`, check for retired/deprecated parameters on `4.6+`/`4.7+`/`5.x` (`assistant` prefill, `budget_tokens`, `thinking.disabled` on `Opus 5.5`/`Sonnet 5.5`, `temperature`/`top_p`/`top_k`, forced `tool_choice={"type": "tool"}` on `5.5`), `citations` + `output_config.format` conflict, or raw JSON schema bounds needing `anthropic.transform_schema()`.
5. On `HTTP 429`, inspect `error.type` and `x-should-retry`: catch **`EnforcedSpendLimitReachedError` before `RateLimitError`** and never retry it or `x-should-retry: false`; mid-stream SSE errors raise `APIStatusError`.
6. On `HTTP 404 not_found_error`, check for a retired model snapshot—never retry `404`; pin an active dated snapshot and run full regression evals.

### Checklist C: Agent Loops, Security & Hooks
1. Check `ResultMessage.subtype` (or `stop_reason` loop cap) to confirm the agent did not hit `error_max_turns` or `error_max_budget_usd`.
2. Verify `PreToolUse` hooks return `hookSpecificOutput.permissionDecision` (not `Stop`'s `{"decision": "block"}`), do not swallow exceptions into `{}`, and set `on_failure="block"`.
3. In Claude Code shell hooks, confirm blocking paths exit with code **`2`** (exit code `1` allows execution).
4. If using `bypassPermissions`, verify mandatory checks are in `PreToolUse` (step 1), not `can_use_tool` (step 5, skipped); in `default` mode without `can_use_tool`, the SDK denies unapproved calls.
5. Ensure untrusted web/PDF/tool text is XML-escaped (`html.escape()`) and processed in a tool-less quarantine subagent (`tools=[]`), remembering the built-in OS sandbox covers **`Bash` only**.
6. Confirm outbound fetch tools block private/loopback/link-local IPs (`SSRF`), `file_id` lookups enforce server-side tenant ownership (`IDOR`), and production avoids the default workspace (and exported `ANTHROPIC_API_KEY` if using `WIF`).

### Checklist D: Evals, Model Upgrades & Claude Code CI
1. Change **one variable at a time** (model snapshot, `effort`, `thinking`, or prompt) and run the full **per-slice** golden suite—never approve on aggregate mean alone.
2. Verify LLM-as-judge runs in a **fresh instance** (never the generating chat) with **`max_tokens=16000`** on `5.5` default `"high"` effort, swapped-order bias checks, imbalanced failure catch rate, and held-out $\kappa \ge 0.70$.
3. In Claude Code headless CI (`claude -p`), confirm `--output-format stream-json` includes **`--verbose`**, permissions use `--permission-mode dontAsk`, `--bare` or `--setting-sources user` guards untrusted repos, clean runners run `claude plugin install` explicitly (only `plugin.json` in `.claude-plugin/`), and CI asserts both `mcp_server_errors == []` and `permission_denials == []`.

---

## 3. Top 12 Common Implementation Mistakes

| # | Common Mistake | Why It Fails | Correct Implementation |
|---|---|---|---|
| **1** | Indexing `response.content[0].text` | Crashes when `thinking` or `tool_use` occupies index `0`. | Filter blocks by `block.type == "text"` after checking `stop_reason`. |
| **2** | Stopping SSE parsing on `content_block_stop` | Drops subsequent text or tool blocks in multi-block turns. | Treat `message_stop` as terminal and read `message_delta.delta.stop_reason`. |
| **3** | Passing `temperature=0` or `budget_tokens` on `4.7+`/`5.x` | Triggers `HTTP 400` invalid request error. | Use `thinking={"type": "adaptive"}` and `output_config={"effort": ...}`. |
| **4** | Using `assistant` prefill on `4.6+`/`5.x` | Triggers `HTTP 400` unsupported parameter error. | Use `output_config.format` with `anthropic.transform_schema()`. |
| **5** | Retrying all `HTTP 429` or `HTTP 404` errors | Wastes quota on hard spend caps (`enforced_spend_limit_reached`) or retired models. | Retry only `rate_limit_error` when `x-should-retry != "false"`. |
| **6** | Putting `cache_control` after user input | Creates a unique prefix every call (`0%` cache hits). | Layer breakpoints on static `Tools -> System -> Static Messages`. |
| **7** | Pairing `clear_tool_uses_20250919` with `compact-2026-01-12` | Incompatible beta versions return `HTTP 400`. | Pair `clear_tool_uses_20250919` with `compact-2026-09-04` (and put `clear_thinking_20251015` first). |
| **8** | Relying on `can_use_tool` under `bypassPermissions` | `permission_mode` approves at step 3 before `can_use_tool` runs at step 5. | Enforce mandatory rules in `PreToolUse` hooks (step 1) with `on_failure="block"`. |
| **9** | Returning `isError: True` on `0` search results | Causes the model to retry a valid empty query repeatedly. | Return `isError: False` with an empty structured list (`{"results": []}`). |
| **10** | Using `pass@k` for unattended production evals | Masks flakiness because only 1 of $k$ runs must pass. | Gate automated workflows on **`pass^k`** and per-slice regression checks. |
| **11** | Trusting client-supplied `file_id` directly | Exposes cross-tenant files (`IDOR`) if `file_id` is guessed or swapped. | Map opaque internal document IDs to `file_id` on the backend after auth checks. |
| **12** | Zipping Batch API results by array index | Batch outputs return out of order, corrupting record mapping. | Tag every request with `custom_id` and reconcile outputs by `result.custom_id`. |
