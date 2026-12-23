# 🔬 `CCDV-F` Artifact Diagnostics (16 Cases)

Each case below presents a broken log, trace, configuration, or Python snippet from a production Claude system alongside the **exact corrected code or configuration** with inline hints. Practice **Constraint-First debugging**: inspect the buggy artifact, pinpoint the root cause, compare the fixed vs. invalid patterns, and test your understanding against the **Twister / Follow-Up** scenario.

---

### `AD01` — Agent Skips Mandatory Compliance Check (`D1.2`, `D8.1`)
- 📦 **Buggy Artifact (System Prompt + Trace):**
  ```text
  system="You MUST call log_compliance_audit before calling issue_refund."
  Trace: [tool_use: issue_refund(amount=450)] -> executed (no log_compliance_audit call)
  ```
- 🔍 **Root Cause:** Compliance enforcement relied solely on a natural-language instruction in the system prompt rather than a deterministic code gate. Because model outputs are probabilistic, even strong prompt wording can be skipped under long or complex contexts.
- ✅ **Fix:** Register a `PreToolUse` hook (`on_failure="block"`) on `issue_refund` that checks application state to confirm `log_compliance_audit` has already run before permitting the refund call to execute.
  ```python
  async def enforce_audit_before_refund(input_data, tool_use_id, context):
      if not context.state.get("compliance_audit_logged"):
          # CORRECT: deterministic block with actionable reason fed back to Claude
          return {
              "hookSpecificOutput": {
                  "hookEventName": "PreToolUse",
                  "permissionDecision": "deny",
                  "permissionDecisionReason": "Call log_compliance_audit before issue_refund.",
              }
          }
      return {}

  # INVALID: omitting on_failure="block" lets unhandled hook errors fail open
  options = ClaudeAgentOptions(
      hooks={"PreToolUse": [HookMatcher(matcher="issue_refund", hooks=[enforce_audit_before_refund], on_failure="block")]}
  )
  ```
- ❌ **Rejected Alternatives:** Adding uppercase `"NEVER"` to the system prompt still leaves enforcement to model discretion. Raising `output_config.effort` to `"max"` increases latency and token cost without guaranteeing deterministic execution.
- 🔄 **Twister / Follow-Up:** If this compliance rule must apply across ten developer repositories using Claude Code, bundle the hook inside a versioned **Claude Code Plugin** rather than asking developers to copy `CLAUDE.md` rules by hand.

---

### `AD02` — Agent Loops Forever on Missing Parameter (`D1.3`, `D6.1`)
- 📦 **Buggy Artifact (Trace):**
  ```text
  Turn 1:      get_order(order_id="John Doe") -> {"error": "not found"}
  Turns 2..15: get_order(order_id="John Doe") -> {"error": "not found"}
  ```
- 🔍 **Root Cause:** Three issues combine here: the `order_id` schema description does not specify the expected format, the tool returns an unactionable `"not found"` error that gives the model no recovery hint, and the agent loop lacks a `max_turns` safety cap.
- ✅ **Fix:** Enforce a `max_turns` bound on the agent loop, clarify the `order_id` schema with an explicit format and example, and return a structured error telling the model how to recover.
  ```python
  # CORRECT: explicit format + example in schema, max_turns cap, and actionable recovery error
  order_tool = {
      "name": "get_order",
      "description": "Look up an order by its ID (format: ORD-<digits>, e.g., ORD-12345). Ask the user if missing.",
      "input_schema": {
          "type": "object",
          "properties": {"order_id": {"type": "string", "pattern": "^ORD-[0-9]+$"}},
          "required": ["order_id"],
          "additionalProperties": False,
      },
  }

  def handle_get_order(order_id: str) -> dict:
      if not order_id.startswith("ORD-"):
          # Hint: return is_error=True with the exact expected format so the model can self-correct
          return {"is_error": True, "content": '{"error": "invalid_order_id_format", "expected": "ORD-<digits>"}'}
      return {"is_error": False, "content": '{"status": "shipped"}'}

  # INVALID: adding get_order_by_name(name="John Doe") risks leaking another customer's order
  ```
- ❌ **Rejected Alternatives:** Adding a `get_order_by_name` lookup tool risks exposing or modifying the wrong customer's order when multiple users share the same name.
- 🔄 **Twister / Follow-Up:** If the agent also accumulates 90,000 tokens of raw order JSON across valid lookups before looping, apply **response shaping** on the tool server so only required fields are returned, and enable tool-output pruning (`clear_tool_uses_20250919`).

---

### `AD03` — Streaming UI Truncates Multi-Block Responses (`D2.1`, `D2.4`)
- 📦 **Buggy Artifact (Python):**
  ```python
  # BUGGY STREAM HANDLER
  for event in stream:
      if event.type == "content_block_delta":
          chunks.append(event.delta.text)
      elif event.type == "content_block_stop":
          break
  ```
- 🔍 **Root Cause:** Exiting the loop on `content_block_stop` stops reading after the very first content block closes (which is often a `thinking` block at index `0` or an introductory text block), leaving later blocks unread and ignoring `message_delta.delta.stop_reason`.
- ✅ **Fix:** Keep consuming events until `event.type == "message_stop"`, read the final `stop_reason` from `message_delta`, and alert the caller whenever `stop_reason == "max_tokens"` indicates output truncation.
  ```python
  # CORRECT: accumulate text deltas across all blocks until message_stop
  chunks: list[str] = []
  stop_reason: str | None = None

  for event in stream:
      if event.type == "content_block_delta" and event.delta.type == "text_delta":
          chunks.append(event.delta.text)
      elif event.type == "message_delta":
          stop_reason = event.delta.stop_reason  # Hint: capture stop_reason here, not on message_start
      elif event.type == "error":
          raise RuntimeError(f"Mid-stream SSE error: {event.error}")  # Never save partial buffers
      elif event.type == "message_stop":
          break

  if stop_reason == "max_tokens":
      raise RuntimeError("Response truncated by max_tokens; raise max_tokens before retrying.")
  ```
- ❌ **Rejected Alternatives:** Switching to non-streaming requests sacrifices interactive responsiveness and still fails to handle `stop_reason` checks properly.
- 🔄 **Twister / Follow-Up:** If the stream emits an `event: error` (`overloaded_error`) after an initial `HTTP 200` and before `message_stop`, discard the partial buffer, treat the request as failed, and retry with exponential backoff and jitter.

---

### `AD04` — MCP Client Fails to Import & Connect (`D2.2`, `D2.3`, `D8.2`)
- 📦 **Buggy Artifact (Python `mcp==2.3.0`):**
  ```python
  from mcp.server.fastmcp import FastMCP
  from mcp.client.streamable_http import streamablehttp_client
  ```
- 🔍 **Root Cause:** The application imports legacy `mcp 1.x` symbols (`FastMCP` and `streamablehttp_client`) that were renamed in `mcp >= 2.0.0`.
- ✅ **Fix:** Update the server import to `from mcp.server import MCPServer` and the client transport import to `streamable_http_client`.
  ```python
  # CORRECT (mcp >= 2.0.0 / 2.3.0)
  from mcp.server import MCPServer
  from mcp.client.streamable_http import streamable_http_client

  mcp = MCPServer("orders-service")

  # INVALID (mcp 1.x legacy names; raises ImportError on mcp 2.3.0):
  # from mcp.server.fastmcp import FastMCP
  # from mcp.client.streamable_http import streamablehttp_client
  ```
- ❌ **Rejected Alternatives:** Pinning `mcp < 2.0.0` permanently leaves the application without the `2026-07-28` stateless core improvements and OAuth 2.1 security fixes.
- 🔄 **Twister / Follow-Up:** If external clients connect over remote Streamable HTTP without `Origin` header validation or OAuth 2.1 audience checks (`RFC 8707` and `RFC 9207`), enforce both at the server boundary to block confused-deputy and DNS-rebinding attacks.

---

### `AD05` — Zero Prompt Cache Reads Despite `cache_control` (`D2.4`, `D5.3`)
- 📦 **Buggy Artifact (Request Payload):**
  ```python
  messages = [
      {"role": "user", "content": [
          {"type": "text", "text": user_question, "cache_control": {"type": "ephemeral"}}
      ]}
  ]
  ```
- 🔍 **Root Cause:** The only `cache_control` breakpoint sits on the per-request `user_question`, which changes on every call and therefore never produces a prefix match. Meanwhile, the static system prompt and tool definitions have no cache breakpoint at all.
- ✅ **Fix:** Place cache breakpoints in the fixed **`Tools -> System -> Messages`** order—right after the static `system` prompt (ensuring it meets the model's `512`, `1,024`, `2,048`, or `4,096` minimum token floor) and after any shared prefix—leaving the dynamic `user_question` uncached at the end.
  ```python
  # CORRECT: cache static system/tools prefix; keep dynamic user_question uncached at the end
  response = client.messages.create(
      model="claude-sonnet-5-5",
      max_tokens=1024,
      tools=STATIC_TOOLS,
      system=[
          {
              "type": "text",
              "text": STATIC_POLICY_INSTRUCTIONS,  # >= 512 tokens on 5.x (1024/2048/4096 on 4.x)
              "cache_control": {"type": "ephemeral"},
          }
      ],
      messages=[{"role": "user", "content": user_question}],
  )
  # INVALID: putting cache_control on user_question or toggling output_config.effort mid-session -> 0% hits
  ```
- ❌ **Rejected Alternatives:** Extending the cache Time To Live (`TTL`) from 5 minutes to 1 hour still yields zero cache hits when the cached prefix changes on every request.
- 🔄 **Twister / Follow-Up:** If moving the breakpoint after a 1,500-token static `system` prompt still yields zero cache reads on `claude-opus-4-7`, the prefix is below that model's **2,048-token** minimum cache floor (whereas `5.x` models require only `512` tokens).

---

### `AD06` — Claude Code CI Job Hangs Waiting for Approval (`D3.1`, `D3.2`, `D8.3`)
- 📦 **Buggy Artifact (GitHub Actions Step):**
  ```bash
  claude "Run unit tests and summarize failures"
  ```
- 🔍 **Root Cause:** Launching `claude` without the `-p` (`--print`) headless flag starts an interactive session that blocks waiting for terminal input and tool-approval prompts on a non-interactive CI runner.
- ✅ **Fix:** Run Claude Code in headless mode with explicit allowlists and non-interactive denial (`dontAsk`).
  ```bash
  # CORRECT: headless (-p), isolated (--bare), strict allowlist (dontAsk), machine-readable JSON
  claude -p "Run unit tests and summarize failures" \
    --bare \
    --permission-mode dontAsk \
    --allowedTools "Read,Grep,Bash(python -m unittest *)" \
    --output-format json

  # INVALID: fake flags (--batch, CLAUDE_HEADLESS=true) or bypassPermissions on shared CI with secrets
  ```
- ❌ **Rejected Alternatives:** Using `bypassPermissions` on a shared runner that holds deployment secrets exposes those credentials if an untrusted pull request triggers arbitrary shell commands.
- 🔄 **Twister / Follow-Up:** If a developer's local `.claude/settings.local.json` allows `Bash(curl *)` while an Enterprise Managed Policy denies `Bash(curl *)`, the Managed Policy wins in every environment because `deny` rules and higher-precedence policies always override local settings.

---

### `AD07` — CI Eval Gate Passes Broken Citations (`D4.1`, `D4.2`)
- 📦 **Buggy Artifact (Eval Output):**
  ```text
  LLM-Judge Coherence: 4.8/5.0 (PASS) — yet 35% of answers cite [Doc-99], which was not in retrieved context.
  ```
- 🔍 **Root Cause:** The evaluation pipeline relied exclusively on a subjective LLM judge scoring fluency and coherence without running a deterministic check to verify that cited document IDs actually existed in the retrieved context.
- ✅ **Fix:** Add a fast Tier 1 Python `unittest` assertion verifying that every cited ID is a subset of the supplied `<document>` IDs, and calibrate the LLM judge against human-labeled faithfulness data (`Cohen's κ >= 0.70`) on a held-out golden set.
  ```python
  # CORRECT: Tier 1 deterministic check runs in milliseconds before any LLM judge
  def assert_citations_valid(cited_ids: set[str], retrieved_ids: set[str]) -> None:
      invented = cited_ids - retrieved_ids
      assert not invented, f"Hallucinated citation IDs not in context: {sorted(invented)}"

  # INVALID: letting an uncalibrated LLM judge grade citation validity without a deterministic subset check
  ```
- ❌ **Rejected Alternatives:** Increasing `max_tokens` gives the model more room to generate text without fixing fabricated citations or uncalibrated grading.
- 🔄 **Twister / Follow-Up:** If an agent succeeds on at least one of three attempts (`pass@3 = 0.90`) but fails consistency across all three (`pass^3 = 0.50`), stabilize the tool schemas and workflow boundaries before deploying to live single-attempt users.

---

### `AD08` — HTTP `400` After Upgrading to `claude-sonnet-5-5` (`D5.1`, `D5.2`)
- 📦 **Buggy Artifact (Python + Error):**
  ```text
  anthropic.BadRequestError: Error code: 400 - {'message': 'budget_tokens is not supported on this model'}
  ```
- 🔍 **Root Cause:** The application still sends legacy `thinking={"type": "enabled", "budget_tokens": 4096}` (or a trailing assistant prefill turn), both of which are rejected with `HTTP 400` on Claude `5.x` models.
- ✅ **Fix:** Migrate to `thinking={"type": "adaptive"}` paired with `output_config={"effort": "high"}`, and remove any trailing assistant prefill or sampling parameters (`temperature`, `top_p`, `top_k`).
  ```python
  # CORRECT (4.7+ / 5.x)
  response = client.messages.create(
      model="claude-sonnet-5-5",
      max_tokens=4096,
      thinking={"type": "adaptive"},
      output_config={"effort": "high"},
      messages=[{"role": "user", "content": prompt}],
  )

  # INVALID (triggers HTTP 400 on 5.x):
  # thinking={"type": "enabled", "budget_tokens": 4096}, temperature=0.0, or {"role": "assistant", "content": "{"}
  ```
- ❌ **Rejected Alternatives:** Retrying `HTTP 400` errors with exponential backoff wastes quota and latency because malformed client payloads never succeed on retry.
- 🔄 **Twister / Follow-Up:** If the service was previously pinned to a retired model such as `claude-sonnet-4-5-20250929` (retired `2026-11-30`), pin `claude-sonnet-5-5` in staging and pass your golden regression suite per segment before promoting to production.

---

### `AD09` — `400` Error Combining Structured Output and Citations (`D6.2`–`D6.4`)
- 📦 **Buggy Artifact (API Call):**
  ```python
  client.messages.create(..., output_config={"format": schema}, citations={"enabled": True})
  ```
- 🔍 **Root Cause:** Strict JSON schema enforcement (`output_config.format`) and the native Citations API (`citations={"enabled": True}`) cannot be enabled together in a single Messages API request.
- ✅ **Fix:** Split the workflow into a two-step pipeline: generate the grounded response with `citations={"enabled": True}` in Step 1 (explicitly allowing `"not found"` abstention), then extract strict JSON with `output_config.format` in Step 2.
  ```python
  # CORRECT Step 1: grounded answer with Citations API only (no output_config.format)
  cited = client.messages.create(
      model="claude-haiku-5-5",
      max_tokens=512,
      messages=[{"role": "user", "content": [
          {"type": "document", "source": {"type": "text", "media_type": "text/plain", "data": policy}, "citations": {"enabled": True}},
          {"type": "text", "text": "Answer using the document, or say 'not found'."},
      ]}],
  )
  # CORRECT Step 2: extract strict JSON from the cited text
  structured = client.messages.create(
      model="claude-haiku-5-5",
      max_tokens=256,
      messages=[{"role": "user", "content": f"Extract fields:\n{cited.content[0].text}"}],
      output_config={"format": {"type": "json_schema", "schema": schema}},
  )
  ```
- ❌ **Rejected Alternatives:** Switching to assistant prefill (`"{"`) returns `HTTP 400` on Claude `4.6+` and `5.x` models.
- 🔄 **Twister / Follow-Up:** If you deploy this pipeline on **Microsoft Foundry**, also remove any calls to the Anthropic Files API or Agent Skills, because Foundry rejects those first-party features with `HTTP 400`.

---

### `AD10` — Over-Privileged Admin Key in Client Bundle (`D7.1`–`D7.3`)
- 📦 **Buggy Artifact (Frontend `.env`):**
  ```env
  VITE_ANTHROPIC_API_KEY=sk-ant-admin01-...
  ```
- 🔍 **Root Cause:** A client-side build variable (`VITE_*`) embeds an Anthropic Admin key directly into public browser JavaScript, exposing organization-wide billing and management access to any user who inspects the bundle.
- ✅ **Fix:** Revoke and rotate the leaked key immediately, route all Claude API requests through an authenticated server-side proxy, and issue separate workspace-scoped keys per environment (`dev`, `staging`, `prod`) with expiration set at creation time.
  ```python
  # CORRECT: server-side proxy reads a workspace-scoped key from secret manager / env
  import os
  from anthropic import Anthropic

  server_client = Anthropic(api_key=os.environ["ANTHROPIC_PROD_WORKSPACE_KEY"])

  # INVALID: sk-ant-admin... (Admin keys fail on Messages API) or shipping any key in frontend JS/mobile binaries
  ```
- ❌ **Rejected Alternatives:** Base64-encoding or obfuscating the key inside the frontend bundle only hides it superficially and can be decoded in seconds from network requests.
- 🔄 **Twister / Follow-Up:** Even behind a server-side proxy, if six unrelated microservices share one workspace-scoped key, split them into per-service keys so a single service compromise or spend spike can be isolated and revoked cleanly.

---

### `AD11` — Vision `28x28` Patch & `8000px` Dimension Rejection (`D2.1`)
- 📦 **Buggy Artifact (Python + Error):**
  ```python
  # Uploads raw 9200x4800 scanned blueprint PNG
  anthropic.BadRequestError: Error code: 400 - {'message': 'image dimensions exceed 8000px limit'}
  ```
- 🔍 **Root Cause:** Claude tokenizes images in `28 x 28` pixel patches (~1 token per patch), automatically downscales long edges above `1568px` (on `<= 4.6`), and rejects any image exceeding `8000px` on either edge (or `> 2000px` in multi-image requests) with `HTTP 400`.
- ✅ **Fix:** Resize images client-side while preserving aspect ratio so the long edge is `<= 1568px` before base64 encoding, preventing `HTTP 400` rejections and reducing upload bandwidth. For dense small handwriting on large site plans, crop to the region of interest and place the image before the question text.
  ```python
  # CORRECT: resize/crop before encoding and place the image block BEFORE the question text
  from PIL import Image

  img.thumbnail((1568, 1568))  # Preserves aspect ratio; keeps long edge <= 1568px
  messages = [{"role": "user", "content": [
      {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": b64_png}},
      {"type": "text", "text": "Read the handwritten dimensions in this cropped corner."},
  ]}]
  # INVALID: re-encoding a 9200x4800 image as lossless PNG without resizing pixel dimensions
  ```
- ❌ **Rejected Alternatives:** Retrying the `HTTP 400` error fails every time, and re-encoding as a lossless PNG without reducing pixel dimensions still exceeds the `8000px` limit.
- 🔄 **Twister / Follow-Up:** If a single request bundles 25 multi-page screenshot images at `2400px` each, downscale them below `2000px` (ideally `<= 1568px`) so the multi-image request does not trigger dimension rejection.

---

### `AD12` — `compact-2026-01-12` + `clear_tool_uses_20250919` Incompatibility (`D6.1`)
- 📦 **Buggy Artifact (Request Payload + Error):**
  ```python
  context_management={
      "edits": [
          {"type": "clear_tool_uses_20250919"},
          {"type": "compact-2026-01-12"},
      ]
  }
  # -> anthropic.BadRequestError: 400 (incompatible context management features)
  ```
- 🔍 **Root Cause:** Threshold-based compaction (`compact-2026-01-12`) cannot be combined with tool-output pruning (`clear_tool_uses_20250919`) in the same API request.
- ✅ **Fix:** Use one strategy per request—or pair `clear_tool_uses_20250919` with on-demand compaction (`compact-2026-09-04`)—and start a fresh session (`/clear`) whenever switching to an unrelated task.
  ```python
  # CORRECT: pair tool-output pruning with on-demand compaction (compact-2026-09-04)
  context_management = {
      "edits": [
          {"type": "clear_tool_uses_20250919"},
          {"type": "compact_20260904"},  # Hint: never pair clear_tool_uses_20250919 with compact-2026-01-12
      ]
  }
  ```
- ❌ **Rejected Alternatives:** Catching and retrying the `HTTP 400` error never succeeds, while removing all context management allows tool outputs to bloat the context window and cause instruction drift.
- 🔄 **Twister / Follow-Up:** If tool outputs bloat the prompt because a lookup tool returns 50 KB of raw JSON per call, apply **response shaping** on the tool server first so only essential fields enter context.

---

### `AD13` — `claude-agent-sdk` Ignores `CLAUDE.md` & Hook Fails Open (`D1.2`, `D7.2`)
- 📦 **Buggy Artifact (SDK Config + Incident Log):**
  ```python
  options = ClaudeAgentOptions(
      setting_sources=["user"],
      permission_mode="acceptEdits",
      hooks={"PreToolUse": [HookMatcher(matcher="wire_funds", hooks=[check_policy])]},
  )
  # Incident: policy service raised TimeoutError -> check_policy crashed -> 2 transfers executed!
  # Also: ./CLAUDE.md and ./.claude/settings.json deny rules were completely ignored.
  ```
- 🔍 **Root Cause:** Passing an explicit `setting_sources=["user"]` list replaces the SDK defaults and omits `"project"`, so repository `./CLAUDE.md` and `./.claude/settings.json` rules never load. In addition, hook callbacks fail open by default when they raise an unhandled exception.
- ✅ **Fix:** Include `"project"` in `setting_sources`, catch timeouts and exceptions inside `check_policy` to return `permissionDecision: "deny"`, and set `on_failure="block"` on `HookMatcher`.
  ```python
  # CORRECT: catch exceptions to fail closed AND set on_failure="block" AND include "project"
  async def check_policy(input_data, tool_use_id, context):
      try:
          allowed = await policy_service.verify(input_data)
      except Exception as exc:
          return {
              "hookSpecificOutput": {
                  "hookEventName": "PreToolUse",
                  "permissionDecision": "deny",
                  "permissionDecisionReason": f"Policy service unavailable ({exc}); failing closed.",
              }
          }
      return {} if allowed else {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": "Policy denied"}}

  options = ClaudeAgentOptions(
      setting_sources=["user", "project"],  # Hint: explicit list replaces defaults, so name "project"
      hooks={"PreToolUse": [HookMatcher(matcher="wire_funds", hooks=[check_policy], on_failure="block")]},
  )
  ```
- ❌ **Rejected Alternatives:** Pasting `./CLAUDE.md` into `system` still leaves `.claude/settings.json` hooks unloaded, and raising the HTTP timeout to 60 seconds still fails open whenever the policy service stays unreachable.
- 🔄 **Twister / Follow-Up:** If an agent is told *"Never edit `/migrations`"* only in its turn-1 prompt and violates that rule immediately after a `compact_boundary` event, move the standing rule into `./CLAUDE.md` (which reloads after compaction) and enforce the hard ban with a `PreToolUse` hook.

---

### `AD14` — `ANTHROPIC_MODEL` Override, `@filename` Hook Bypass & `bypassPermissions` (`D2.3`, `D3.1`, `D7.2`)
- 📦 **Buggy Artifact (Environment + Trace):**
  ```bash
  # .claude/settings.json pins "claude-sonnet-5-5", yet /model shows "claude-haiku-5-5"
  $ env | grep ANTHROPIC_MODEL
  ANTHROPIC_MODEL=claude-haiku-5-5

  # Claude Code prompt: "@.env.production summarize keys" -> PreToolUse(Read) hook log: 0 entries!
  # SDK agent with permission_mode="bypassPermissions" + can_use_tool() -> still pushed to main!
  ```
- 🔍 **Root Cause:** Three precedence and boundary rules are at play: first, an exported `ANTHROPIC_MODEL` environment variable overrides `settings.json` model pins; second, `@filename` mentions inject file contents directly into context without making a tool call, so tool hooks never see them; third, SDK permission evaluation runs `PreToolUse` hooks -> `deny`/`ask` rules -> `permission_mode` -> `allow` rules -> `can_use_tool`, so `bypassPermissions` approves calls before `can_use_tool` is consulted.
- ✅ **Fix:** Unset `ANTHROPIC_MODEL` so project settings apply, keep raw secrets out of reachable workspace files (and enforce ignore/permission rules), and move mandatory invariants such as blocking `git push` to `main` from `can_use_tool` into a `PreToolUse` hook (`on_failure="block"`).
  ```bash
  # CORRECT (CLI): unset ANTHROPIC_MODEL so .claude/settings.json model pin takes effect
  unset ANTHROPIC_MODEL  # PowerShell: Remove-Item Env:ANTHROPIC_MODEL
  ```
  ```python
  # CORRECT (SDK): enforce hard git-push blocks in PreToolUse (runs BEFORE bypassPermissions)
  # INVALID: relying on can_use_tool() when permission_mode="bypassPermissions"
  options = ClaudeAgentOptions(
      permission_mode="bypassPermissions",
      hooks={"PreToolUse": [HookMatcher(matcher="Bash", hooks=[deny_push_to_main], on_failure="block")]},
  )
  ```
- ❌ **Rejected Alternatives:** Adding `"Never push to main"` to `CLAUDE.md` is advisory rather than deterministic, and widening regexes inside `can_use_tool` has no effect when `bypassPermissions` approves the call earlier in the pipeline.
- 🔄 **Twister / Follow-Up:** On a fresh CI runner where `.claude/settings.json` enables a marketplace plugin and `claude -p "/org:release"` fails with *"skill not found"*, register the marketplace and run `claude plugin install` in the CI setup step.

---

### `AD15` — Empty Thinking Blocks + High Output Bill & `max_tokens` Truncation (`D4.2`, `D5.1`, `D5.3`)
- 📦 **Buggy Artifact (API Response + Billing Usage):**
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
- 🔍 **Root Cause:** `max_tokens=2000` caps thinking tokens and visible text combined, so high `effort` consumed nearly the entire budget in reasoning before the answer finished. Furthermore, when thinking display is omitted, the response shows `thinking: ""` while still billing all internal thinking tokens at output-token rates.
- ✅ **Fix:** Raise `max_tokens` (or lower `output_config.effort` on straightforward tasks) so visible text is never cut off, and set `thinking={"type": "adaptive", "display": "summarized"}` during debugging to inspect reasoning summaries.
  ```python
  # CORRECT: raise max_tokens above reasoning + answer needs, and set display="summarized" when debugging
  response = client.messages.create(
      model="claude-sonnet-5-5",
      max_tokens=8192,
      thinking={"type": "adaptive", "display": "summarized"},
      output_config={"effort": "medium"},  # Lower effort for simple extraction to cut output spend
      messages=messages,
  )
  # INVALID: capping max_tokens=500 while keeping effort="high" (truncates visible JSON/text)
  ```
- ❌ **Rejected Alternatives:** Treating `stop_reason == "max_tokens"` as a safety refusal misdiagnoses the stop reason (refusals return `stop_reason == "refusal"`), and caching the 1,150-token input prompt ignores the output tokens that drive roughly 92% of the bill.
- 🔄 **Twister / Follow-Up:** If a 24,000-token cached system prompt shows zero cache reads when tool calls take 6 to 9 minutes between turns, switch the cache breakpoints from the default 5-minute TTL to the 1-hour TTL (`ttl: "1h"`).

---

### `AD16` — Streamed `input_json_delta` Partial Parse & `.csv` in `document` Block (`D2.4`, `D4.2`)
- 📦 **Buggy Artifact (SSE Handler + Files API Call):**
  ```python
  # Bug 1: calling json.loads() on every input_json_delta event
  if event.type == "content_block_delta" and event.delta.type == "input_json_delta":
      dispatch_tool(json.loads(event.delta.partial_json))  # Crashes or runs truncated args!

  # Bug 2: sending .csv and .docx file_ids in "type": "document" -> HTTP 400 invalid file type
  ```
- 🔍 **Root Cause:** `input_json_delta` emits partial JSON string fragments that can accidentally parse mid-stream (for example, an incomplete array of discounts); complete arguments are guaranteed only when `content_block_stop` arrives. For the Files API, `document` blocks support PDF and plain text only.
- ✅ **Fix:** Buffer `partial_json` fragments keyed by block `index` and call `json.loads()` only once that block's `content_block_stop` event arrives. Convert `.docx` files to plain text or PDF for `document` blocks, and pass `.csv` files for calculation inside a `container_upload` block with code execution enabled.
  ```python
  # CORRECT (Bug 1): buffer partial_json by block index; parse ONLY at content_block_stop
  json_buffers: dict[int, list[str]] = {}
  if event.type == "content_block_delta" and event.delta.type == "input_json_delta":
      json_buffers.setdefault(event.index, []).append(event.delta.partial_json)
  elif event.type == "content_block_stop" and event.index in json_buffers:
      tool_args = json.loads("".join(json_buffers.pop(event.index)))

  # CORRECT (Bug 2): .csv calculation uses container_upload (not document block)
  csv_block = {"type": "container_upload", "file_id": server_mapped_csv_file_id}
  ```
- ❌ **Rejected Alternatives:** Wrapping `json.loads()` in `try/except` and dispatching on the first successful parse still dispatches truncated arguments, and retrying `HTTP 400 invalid file type` with backoff fails on a deterministic validation error.
- 🔄 **Twister / Follow-Up:** If a customer browser submits `{ "file_id": "file_..." }` to `/ask`, never accept raw `file_id` values from the client—map authenticated user or session document UUIDs to `file_id` server-side to prevent cross-tenant IDOR access.
