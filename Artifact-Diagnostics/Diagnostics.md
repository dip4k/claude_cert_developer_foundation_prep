# 🔬 `CCDV-F` Artifact Diagnostics (16 Cases)

Analyze each broken log, trace, config, or Python snippet below. Identify the root cause, apply the exact fix, verify why tempting alternatives fail, and practice the **Twister / Follow-Up** constraint flip.

---

### `AD01` — Agent Skips Mandatory Compliance Check (`D1.2`, `D8.1`)
- 📦 **Artifact (System Prompt + Trace):**
  `system="You MUST call log_compliance_audit before calling issue_refund."`
  `Trace: [tool_use: issue_refund(amount=450)] -> executed` (no `log_compliance_audit` call).
- 🔍 **Root Cause:** Enforcement relied solely on a system-prompt instruction rather than a deterministic hook.
- ✅ **Fix:** Add a `PreToolUse` hook (`on_failure="block"`) on `issue_refund` that verifies `log_compliance_audit` ran in the current state before allowing execution.
- ❌ **Rejected Alternatives:** Adding uppercase `"NEVER"` to the system prompt (still probabilistic); raising `effort="max"` (increases latency without deterministic enforcement).
- 🔄 **Twister / Follow-Up:** If the compliance rule must also apply across 10 developer repos using Claude Code, bundle the hook inside a versioned **Claude Code Plugin** rather than relying on per-developer `CLAUDE.md` edits.

---

### `AD02` — Agent Loops Forever on Missing Parameter (`D1.3`, `D6.1`)
- 📦 **Artifact (Trace):**
  `Turn 1: get_order(order_id="John Doe") -> {"error": "not found"}`
  `Turn 2..15: get_order(order_id="John Doe") -> {"error": "not found"}`
- 🔍 **Root Cause:** Vague tool error (`"not found"`) + missing `max_turns` cap + unclear `order_id` schema description.
- ✅ **Fix:** Set `max_turns` on the agent loop, update the `order_id` schema with format/example (`"ORD-12345"`), and return a structured error: `{"error": "invalid_order_id_format", "expected": "ORD-<digits>", "action": "Ask user for order ID"}`.
- ❌ **Rejected Alternatives:** Adding `get_order_by_name` (risks returning wrong customer's order on common names).
- 🔄 **Twister / Follow-Up:** If the agent *also* accumulates 90K tokens of raw order JSON across valid lookups before looping, add **response shaping** (return only needed fields) and tool-output pruning (`clear_tool_uses_20250919`).

---

### `AD03` — Streaming UI Truncates Multi-Block Responses (`D2.1`, `D2.4`)
- 📦 **Artifact (Python):**
  ```python
  # BUGGY STREAM HANDLER
  for event in stream:
      if event.type == "content_block_delta":
          chunks.append(event.delta.text)
      elif event.type == "content_block_stop":
          break
  ```
- 🔍 **Root Cause:** Breaking on `content_block_stop` exits after the first block (e.g., thinking or first text block) and ignores `message_delta.delta.stop_reason`.
- ✅ **Fix:** Continue until `event.type == "message_stop"`, capture `stop_reason` from `message_delta`, and flag `"max_tokens"` truncation to the caller.
- ❌ **Rejected Alternatives:** Switching to non-streaming (breaks interactive UX without fixing `stop_reason` inspection).
- 🔄 **Twister / Follow-Up:** If the stream instead emits `event.type == "error"` (`overloaded_error`) before `message_stop`, treat the response as incomplete and retry with exponential backoff + jitter.

---

### `AD04` — MCP Client Fails to Import & Connect (`D2.2`, `D2.3`, `D8.2`)
- 📦 **Artifact (Python `mcp==2.3.0`):**
  ```python
  from mcp.server.fastmcp import FastMCP
  from mcp.client.streamable_http import streamablehttp_client
  ```
- 🔍 **Root Cause:** Uses deprecated `mcp 1.x` symbol names removed/renamed in `mcp>=2.0.0`.
- ✅ **Fix:** Update imports to `from mcp.server import MCPServer` and `streamable_http_client`.
- ❌ **Rejected Alternatives:** Pinning `mcp<2.0.0` permanently (misses `2026-07-28` stateless core and OAuth 2.1 security fixes).
- 🔄 **Twister / Follow-Up:** If an external client connects over Streamable HTTP without `Origin` validation or OAuth 2.1 audience checks (RFC 8707/9207), enforce both at the server boundary to prevent confused-deputy and DNS-rebinding attacks.

---

### `AD05` — Zero Prompt Cache Reads Despite `cache_control` (`D2.4`, `D5.3`)
- 📦 **Artifact (Request Payload):**
  ```python
  messages = [
      {"role": "user", "content": [
          {"type": "text", "text": user_question, "cache_control": {"type": "ephemeral"}}
      ]}
  ]
  ```
- 🔍 **Root Cause:** The only `cache_control` breakpoint is placed on per-request `user_question`, making every prefix unique, and the static system prompt has no breakpoint.
- ✅ **Fix:** Place `cache_control` after the static `system` prompt (meeting the model's `512`/`1,024`/`2,048`/`4,096` token floor) and after any periodic shared context, leaving `user_question` uncached at the end.
- ❌ **Rejected Alternatives:** Increasing cache TTL to 1 hour (still 0% hits if prefixes never match).
- 🔄 **Twister / Follow-Up:** If moving the breakpoint after a `1,500`-token static `system` prompt still yields `0` cache reads on `claude-opus-4-7`, you are below its **`2,048`-token** minimum cache floor (`512` on `5.x`).

---

### `AD06` — Claude Code CI Job Hangs Waiting for Approval (`D3.1`, `D3.2`, `D8.3`)
- 📦 **Artifact (GitHub Actions Step):**
  `claude "Run unit tests and summarize failures"`
- 🔍 **Root Cause:** Running `claude` interactively in CI without `-p` (`--print`) causes the process to wait for interactive terminal input/permission prompts.
- ✅ **Fix:** Use headless mode with scoped permissions: `claude -p "Run unit tests and summarize failures" --output-format json`.
- ❌ **Rejected Alternatives:** Embedding `ANTHROPIC_API_KEY` in a frontend script or running `bypassPermissions` on an untrusted PR without container isolation.
- 🔄 **Twister / Follow-Up:** If a developer's local `.claude/settings.local.json` tries to allow `Bash(curl *)` while CI/laptops are governed by an Enterprise Managed Policy denying `Bash(curl *)`, the Managed Policy wins regardless of local settings.

---

### `AD07` — CI Eval Gate Passes Broken Citations (`D4.1`, `D4.2`)
- 📦 **Artifact (Eval Output):**
  `LLM-Judge Coherence: 4.8/5.0 (PASS)` — yet 35% of answers cite `[Doc-99]` which was not in the retrieved context.
- 🔍 **Root Cause:** Evaluation relied only on a subjective LLM judge without deterministic citation verification against supplied document IDs.
- ✅ **Fix:** Add a deterministic Python check verifying every cited ID exists in the supplied `<document>` list, and calibrate the LLM judge against human-labeled faithfulness data.
- ❌ **Rejected Alternatives:** Increasing `max_tokens` (does not fix fabricated citations).
- 🔄 **Twister / Follow-Up:** If an agent passes 1 of 3 tries (`pass@3 = 0.90`) but fails consistency across all 3 (`pass^3 = 0.50`), stabilize tool schemas and workflow steps before shipping to production.

---

### `AD08` — HTTP `400` After Upgrading to `claude-sonnet-5-5` (`D5.1`, `D5.2`)
- 📦 **Artifact (Python + Error):**
  `anthropic.BadRequestError: Error code: 400 - {'message': 'budget_tokens is not supported on this model'}`
- 🔍 **Root Cause:** Code passed legacy `thinking={"type": "enabled", "budget_tokens": 4096}` and/or assistant prefill to a `5.x` model.
- ✅ **Fix:** Switch to `thinking={"type": "adaptive"}` with `output_config={"effort": "high"}` and remove any assistant prefill.
- ❌ **Rejected Alternatives:** Retrying `400` errors with exponential backoff (client payload errors never succeed on retry).
- 🔄 **Twister / Follow-Up:** If the same service was previously pinned to `claude-sonnet-4-5-20250929` (retired `2026-11-30`), pin `claude-sonnet-5-5` in staging and pass your golden regression suite before cutover.

---

### `AD09` — `400` Error Combining Structured Output and Citations (`D6.2`–`D6.4`)
- 📦 **Artifact (API Call):**
  `client.messages.create(..., output_config={"format": schema}, citations={"enabled": True})`
- 🔍 **Root Cause:** `output_config.format` is incompatible with the Citations API in a single request.
- ✅ **Fix:** Either run a two-step pipeline (extract grounded citations first, then format into strict JSON) or use defensive parsing on cited output.
- ❌ **Rejected Alternatives:** Switching to assistant prefill (returns `400` on Claude `4.6+`).
- 🔄 **Twister / Follow-Up:** If you migrate the same pipeline to **Microsoft Foundry**, also ensure you are not calling the Anthropic Files API or Agent Skills, as Foundry rejects both with `400`.

---

### `AD10` — Over-Privileged Admin Key in Client Bundle (`D7.1`–`D7.3`)
- 📦 **Artifact (Frontend `.env`):**
  `VITE_ANTHROPIC_API_KEY=sk-ant-admin01-...`
- 🔍 **Root Cause:** Exposes an **admin** API key in client-side browser code (`VITE_*` variables are bundled into public JS).
- ✅ **Fix:** Revoke and rotate the key immediately, move all Anthropic SDK calls behind a server-side API proxy, and issue workspace-scoped keys per environment (`dev`/`staging`/`prod`).
- ❌ **Rejected Alternatives:** Base64-encoding the key in the frontend bundle (trivial to decode).
- 🔄 **Twister / Follow-Up:** Even behind a server-side proxy, if one workspace-scoped key is shared across 6 unrelated microservices, split into per-service keys so a single service compromise or spend spike is isolated.

---

### `AD11` — Vision `28x28` Patch & `8000px` Dimension Rejection (`D2.1`)
- 📦 **Artifact (Python + Error):**
  ```python
  # Uploads raw 9200x4800 scanned blueprint PNG
  anthropic.BadRequestError: Error code: 400 - {'message': 'image dimensions exceed 8000px limit'}
  ```
- 🔍 **Root Cause:** Claude tokenizes images in **`28 x 28` pixel patches** (~1 token per patch):
  - **Auto-downscale:** Long edges above **`1568px`** (`<=4.6`) are downscaled server-side.
  - **Hard HTTP `400` limit:** Rejects images above **`8000px`** on either edge (or **`> 2000px`** in multi-image requests).
- ✅ **Fix:** Pre-resize images client-side (preserving aspect ratio) so the long edge is `<= 1568px` before base64 encoding, eliminating `400` rejections and wasted upload bandwidth.
- ❌ **Rejected Alternatives:** Retrying the `400` error with backoff (deterministic dimension failure); base64-compressing JPEG quality without resizing pixel dimensions (still `> 8000px`, still fails `400`).
- 🔄 **Twister / Follow-Up:** If a single request bundles 25 multi-page screenshot images at `2400px` each, resize them below `2000px` (or `<= 1568px`) to avoid multi-image `> 2000px` dimension rejection.

---

### `AD12` — `compact-2026-01-12` + `clear_tool_uses_20250919` Incompatibility (`D6.1`)
- 📦 **Artifact (Request Payload + Error):**
  ```python
  # Long-running coding agent payload
  context_management={
      "edits": [
          {"type": "clear_tool_uses_20250919"},
          {"type": "compact-2026-01-12"},
      ]
  }
  # -> anthropic.BadRequestError: 400 (incompatible context management features)
  ```
- 🔍 **Root Cause:** Threshold-based compaction (`compact-2026-01-12`) cannot be combined with context editing (`context-management-2025-06-27` / `clear_tool_uses_20250919`) in the same API request.
- ✅ **Fix:** Use **one** strategy per request—either `clear_tool_uses_20250919` for lightweight tool-output pruning, or `compact-2026-01-12` / on-demand `compact-2026-09-04` for full conversation compaction—and start a fresh session when switching tasks.
- ❌ **Rejected Alternatives:** Leaving both enabled and catching `400` to retry (never succeeds); removing all context management (causes 120K-token tool-output bloat and instruction drift).
- 🔄 **Twister / Follow-Up:** If the agent's tool outputs are bloated because each `get_logs` call returns 50 KB of raw metadata, apply **response shaping** at the tool boundary first so context fills much more slowly.

---

### `AD13` — `claude-agent-sdk` Ignores `CLAUDE.md` & Hook Fails Open (`D1.2`, `D7.2`)
- 📦 **Artifact (SDK Config + Incident Log):**
  ```python
  options = ClaudeAgentOptions(
      setting_sources=["user"],
      permission_mode="acceptEdits",
      hooks={"PreToolUse": [HookMatcher(matcher="wire_funds", hooks=[check_policy])]},
  )
  # Incident: policy service raised TimeoutError -> check_policy crashed -> 2 transfers executed!
  # Also: ./CLAUDE.md and ./.claude/settings.json deny rules were completely ignored.
  ```
- 🔍 **Root Cause:** Passing an explicit `setting_sources=["user"]` list replaces the defaults and drops `"project"`, so `./CLAUDE.md` and `./.claude/settings.json` are never loaded. In addition, hook callbacks **fail open** by default when they raise an unhandled exception.
- ✅ **Fix:** Include `"project"` in `setting_sources` (`["user", "project"]`), catch timeouts/exceptions inside `check_policy` to return `permissionDecision: "deny"`, and set `on_failure="block"` on `HookMatcher`.
- ❌ **Rejected Alternatives:** Pasting `CLAUDE.md` into `system` (still leaves `.claude/settings.json` hooks unloaded); increasing the HTTP timeout to 60s (still fails open when the service stays down).
- 🔄 **Twister / Follow-Up:** If an agent is told *"Never edit `/migrations`"* only in its turn-1 prompt and breaks that rule after a `compact_boundary` event, move the standing rule into `./CLAUDE.md` (reloaded after compaction) and back it with a `PreToolUse` hook.

---

### `AD14` — `ANTHROPIC_MODEL` Override, `@filename` Hook Bypass & `bypassPermissions` (`D2.3`, `D3.1`, `D7.2`)
- 📦 **Artifact (Environment + Trace):**
  ```bash
  # .claude/settings.json pins "claude-sonnet-5-5", yet /model shows "claude-haiku-5-5"
  $ env | grep ANTHROPIC_MODEL
  ANTHROPIC_MODEL=claude-haiku-5-5

  # Claude Code prompt: "@.env.production summarize keys" -> PreToolUse(Read) hook log: 0 entries!
  # SDK agent with permission_mode="bypassPermissions" + can_use_tool() -> still pushed to main!
  ```
- 🔍 **Root Cause:** Three distinct precedence/boundary rules: (1) an exported `ANTHROPIC_MODEL` env var overrides `settings.json` model pins; (2) `@filename` injects file contents directly without a tool call, so tool hooks never see it; (3) SDK permission checks run `PreToolUse` -> `deny/ask` -> `permission_mode` -> `allow` -> `can_use_tool`, so `bypassPermissions` approves calls *before* `can_use_tool` runs.
- ✅ **Fix:** Unset `ANTHROPIC_MODEL`, keep secrets out of reachable workspace files (and enforce ignore/permission rules), and move mandatory invariants like blocking `git push main` from `can_use_tool` into a `PreToolUse` hook (`on_failure="block"`).
- ❌ **Rejected Alternatives:** Adding `"Never push to main"` to `CLAUDE.md` (advisory only); widening regexes inside `can_use_tool` (still bypassed under `bypassPermissions`).
- 🔄 **Twister / Follow-Up:** On a fresh CI runner where `.claude/settings.json` enables a marketplace plugin and `claude -p "/org:release"` fails with *"skill not found"*, run `claude plugin install` in the CI setup step.

---

### `AD15` — Empty Thinking Blocks + High Output Bill & `max_tokens` Truncation (`D4.2`, `D5.1`, `D5.3`)
- 📦 **Artifact (API Response + Billing Usage):**
  ```json
  {
    "stop_reason": "max_tokens",
    "content": [
      {"type": "thinking", "thinking": ""},
      {"type": "text", "text": "The contract contains three indemnity clauses."}
    ],
    "usage": {"input_tokens": 1150, "output_tokens": 1998}
  }
  ```
- 🔍 **Root Cause:** `max_tokens=2000` caps **thinking tokens and visible text together**, so high `effort` consumed almost the entire budget in thinking before text finished. Meanwhile, omitted thinking display returns `thinking: ""` while **still billing all thinking tokens at output rates**.
- ✅ **Fix:** Raise `max_tokens` (or lower `output_config.effort` on simple tasks) so visible text is never truncated, and set `thinking={"type": "adaptive", "display": "summarized"}` when debugging to inspect reasoning summaries.
- ❌ **Rejected Alternatives:** Treating `stop_reason == "max_tokens"` as a safety refusal (refusals return `stop_reason == "refusal"`); caching the 1,150-token input prompt to fix an output-dominated bill (`92%` of cost is output tokens).
- 🔄 **Twister / Follow-Up:** If a `24,000`-token cached system prompt shows `0%` cache reads when tool calls take `6–9` minutes between turns, switch the cache TTL from `5m` to `1h` (`ttl: "1h"`).

---

### `AD16` — Streamed `input_json_delta` Partial Parse & `.csv` in `document` Block (`D2.4`, `D4.2`)
- 📦 **Artifact (SSE Handler + Files API Call):**
  ```python
  # Bug 1: calling json.loads() on every input_json_delta event
  if event.type == "content_block_delta" and event.delta.type == "input_json_delta":
      dispatch_tool(json.loads(event.delta.partial_json))  # Crashes or runs truncated args!

  # Bug 2: sending .csv and .docx file_ids in "type": "document" -> HTTP 400 invalid file type
  ```
- 🔍 **Root Cause:** `input_json_delta` streams raw JSON string fragments that can accidentally parse mid-stream (e.g., an incomplete list); full arguments are only guaranteed at `content_block_stop`. For Files API blocks, `document` accepts PDF and plain text only.
- ✅ **Fix:** Buffer `partial_json` strings keyed by block `index` and call `json.loads()` only on that block's `content_block_stop`. Convert `.docx` to text/PDF for `document` blocks, and pass `.csv` files for arithmetic in a `container_upload` block with code execution.
- ❌ **Rejected Alternatives:** Wrapping `json.loads()` in `try/except` and dispatching on first success (still dispatches truncated lists); retrying `HTTP 400 invalid file type` with backoff (deterministic validation error).
- 🔄 **Twister / Follow-Up:** If a customer browser submits `{ "file_id": "file_..." }` to `/ask`, never trust client-supplied `file_id` values—map authenticated user/session document UUIDs to `file_id` server-side.
