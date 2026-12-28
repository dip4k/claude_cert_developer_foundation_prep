# 🌐 Domain 2: Applications and Integration (`20%`)

🎯 **Blueprint Target:** ~12 of 60 scored items (highest-weighted domain) · 🔑 **Named Skills (`v1.1`):** `Messages API Mechanics`, `Application Boundary and Surface Behavior`, `Configuration and SDLC Integration` (Software Development Life Cycle, `SDLC`), `Integration Resilience` · 🗺️ [Coverage Matrix](../Coverage-Matrix.md)

---

## 1. Exam Scope & Objective Coverage Map

Domain 2 carries the **highest weight (`20%`)** on Claude Certified Developer — Foundations (`CCDV-F v1.1`, ~12 of 60 scored items). Production failures cluster at the integration boundary:
- ⏹️ **Stopping a stream on the wrong Server-Sent Events (`SSE`) event:** Exiting when `content_block_stop` arrives cuts off multi-block responses after an initial thinking or text block instead of waiting for `message_stop`.
- 🔁 **Retrying non-retryable Hypertext Transfer Protocol (`HTTP`) `400` or spend-cap errors:** Wrapping every failure in exponential backoff wastes quota and triggers retry storms when the underlying request is invalid or a workspace spend cap is reached.
- 📦 **Overlooking cloud-provider payload caps:** Sending large inline Portable Document Format (`PDF`) files or calling first-party beta endpoints on Amazon Bedrock, Google Vertex AI, or Microsoft Foundry causes unexpected `HTTP 400` rejections.
- 🧱 **Assuming `claude.ai` surface behavior applies to raw Application Programming Interface (`API`) calls:** Raw `/v1/messages` requests carry zero hidden scaffolding, so your backend must explicitly supply conversation history, workspace rules, and tool execution.

| `v1.1` Named Skill | Study Guide Section | Scenario Bank (`Scenarios.md`) | Artifact Diagnostics (`Diagnostics.md`) | Question Bank (`Questions.md`) |
|---|---|---|---|---|
| **1. Messages API Mechanics** | [Section 3](#3-core-mental-model-stateless-request-response-state-machine--streaming), [Section 4.1](#41-messages-api-mechanics), [Section 5](#5-progressive-worked-examples-python-312) | [`S05`](../Scenario-Bank/Scenarios.md#s05--streaming-multi-block-truncation-bug-d21-messages-api--sse-lifecycle), [`S06`](../Scenario-Bank/Scenarios.md#s06--overnight-50000-document-classification-d21-realtime-vs-batch--zdr) | [`AD03`](../Artifact-Diagnostics/Diagnostics.md#ad03--streaming-ui-truncates-multi-block-responses-d21-d24), [`AD11`](../Artifact-Diagnostics/Diagnostics.md#ad11--vision-28x28-patch--8000px-dimension-rejection-d21) | `Q06`, `Q07` |
| **2. Application Boundary and Surface Behavior** | [Section 4.2](#42-application-boundary-and-surface-behavior-first-party-api-vs-managed-surfaces) | [`S07`](../Scenario-Bank/Scenarios.md#s07--surface-instruction-differences--cloud-parity-d22-d24) | [`AD04`](../Artifact-Diagnostics/Diagnostics.md#ad04--mcp-client-fails-to-import--connect-d22-d23-d82) | `Q08` |
| **3. Configuration and SDLC Integration** | [Section 4.3](#43-configuration-and-sdlc-integration-versioning-prompts-schemas-and-model-pins) | [`S08`](../Scenario-Bank/Scenarios.md#s08--regulated-pipeline-model-pinning--retirement-d23-sdlc--deprecations) | [`AD04`](../Artifact-Diagnostics/Diagnostics.md#ad04--mcp-client-fails-to-import--connect-d22-d23-d82) | `Q09` |
| **4. Integration Resilience** | [Section 4.4](#44-integration-resilience-files-api--cloud-parity), [Section 7](#7-failure-modes--troubleshooting) | [`S07`](../Scenario-Bank/Scenarios.md#s07--surface-instruction-differences--cloud-parity-d22-d24), [`S09`](../Scenario-Bank/Scenarios.md#s09--retry-storm-on-400-and-429-spend-cap-d24-integration-resilience) | [`AD03`](../Artifact-Diagnostics/Diagnostics.md#ad03--streaming-ui-truncates-multi-block-responses-d21-d24), [`AD05`](../Artifact-Diagnostics/Diagnostics.md#ad05--zero-prompt-cache-reads-despite-cache_control-d24-d53) | `Q10`, `Q11` |

Before diving into code-level mechanics, verify which foundational concepts transfer from architecture work and which SDK-specific details you need to practice hands-on.

---

## 2. Prerequisites & Exam Focus

Before studying Domain 2, make sure you are comfortable with HTTP status semantics (`4xx` client fixes versus transient `5xx` and `429` capacity errors), the Python `anthropic>=2.14.0` Software Development Kit (`SDK`, including `Anthropic`, `AsyncAnthropic`, and Pydantic `.parse()`), and JavaScript Object Notation (`JSON`) Schema (`additionalProperties: false`). On `CCDV-F`, this domain tests **exact API mechanics** rather than general prompting: you must know which authentication headers are required (`x-api-key` and `anthropic-version`, with no `Idempotency-Key` on `/v1/messages`), how `message_stop` differs from `content_block_stop`, why `429 rate_limit_error` is retryable while `enforced_spend_limit_reached` must halt, which `400` incompatibilities break `4.6+` and `5.x` upgrades (`budget_tokens` and trailing assistant prefill), and where Files API cloud-parity limits apply.

---

## 3. Core Mental Model: Stateless Request-Response State Machine & Streaming

Every Messages API integration is a **stateless request/response state machine**. Unlike a chat User Interface (`UI`) that stores conversation history for you, `POST /v1/messages` is stateless. Your application must send the full `messages` array on every turn. The array must strictly alternate between `user` and `assistant` turns and start with `user`.

With streaming enabled (`stream=True`), the API sends typed `SSE` events across one or more content blocks (for example, `thinking` at `index=0`, `text` at `index=1`, and `tool_use` at `index=2`):
- **📄 `content_block_stop`:** This event finishes *one paragraph* inside a multi-part letter, such as a `thinking` block at `index=0`. Never close your stream here, because additional `text` or `tool_use` blocks may still follow.
- **✉️ `message_stop`:** This terminal event finishes and seals the *entire letter*. Accumulate every content block until `message_stop` arrives so you never return a truncated response.
- **🏁 `message_delta`:** This event carries the final `stop_reason` and cumulative output usage, telling your application loop whether Claude finished naturally, hit `max_tokens`, or paused for `tool_use`.

```mermaid
---
config:
  fontFamily: "Arial, sans-serif"
---
sequenceDiagram
    participant App as "Python Application"
    participant API as "Anthropic<br/>Messages API"
    App->>API: "POST /v1/messages (stream=True)"
    API-->>App: message_start
    API-->>App: "content_block_start<br/>(index=0, thinking or text)"
    API-->>App: content_block_delta
    API-->>App: "content_block_stop<br/>(index=0 - NOT end of response)"
    API-->>App: "content_block_start<br/>(index=1, text or tool_use)"
    API-->>App: content_block_delta
    API-->>App: "content_block_stop (index=1)"
    API-->>App: "message_delta (stop_reason:<br/>end_turn / tool_use / max_tokens)"
    API-->>App: "message_stop (Terminal Event)"
```

```mermaid
---
config:
  fontFamily: "Arial, sans-serif"
  flowchart:
    padding: 16
---
flowchart TD
    ERR{"API Status or\nStream Outcome?"} -->|"Transient / Rate Limit"| RET["Retry With Backoff + Jitter\n429 rate_limit_error, 500/504/529;\nmid-stream SSE error (discard partial)"]
    ERR -->|"Client Error / Spend Cap"| STOP["Halt Immediately (Never Retry)\n400 / 404 retired model;\n429 enforced_spend_limit_reached"]
    ERR -->|"HTTP 200 Terminal Reason"| TERM["Handle Explicit stop_reason\nmax_tokens / refusal /\nschema_enforcement_failed (billed)"]
```

Now that the core streaming and turn-taking mental model is clear, let us examine the exact headers, payload rules, schemas, and cloud boundaries you must implement in production.

---

## 4. Concepts & Technical Deep Dives

### 4.1 Messages API Mechanics

#### Client-Server Architecture & API Authentication Headers
Every Messages API call follows a standard client-server HTTPS boundary (`POST /v1/messages`) where your **server-side backend** holds credentials and constructs requests:

- **`x-api-key`:** This header authenticates your organization or workspace on every request. Always store it in a server-side secrets manager or environment variable, and never embed it in browser JavaScript, mobile apps, or Git repositories.
- **`anthropic-version` (`2026-10-21` vs. legacy `2023-06-01`):** This required protocol version header is sent automatically by the official Python (`anthropic >= 2.0.0`) and TypeScript (`@anthropic-ai/sdk >= 1.0.0`) SDKs (defaulting to **`2026-10-21`**, which **removed `temperature`, `top_p`, and `top_k`** and returns `HTTP 400` even if set to default values). Always include `anthropic-version` explicitly when calling the API with raw `curl` or `httpx`.
- **`anthropic-beta`:** This comma-separated header opts a request into beta capabilities, such as `context-management-2025-06-27` for context editing or `server-side-fallback-2026-07-01` for safety refusal fallbacks. (The Files API is now Generally Available (`GA`) via `client.files.upload()` without a beta header.)
- **No `Idempotency-Key` on `/v1/messages`:** The official Python SDK (`anthropic>=2.14.0`) does **not** attach an `Idempotency-Key` header on `/v1/messages`. Applications must handle deduplication at the business-logic layer if a timeout leaves request state ambiguous. ([Streaming Messages](https://platform.claude.com/docs/en/build-with-claude/streaming))

#### Message Structure & Tool-Use Turn Rules
Because `POST /v1/messages` is completely stateless, Anthropic's servers do not remember what you or Claude said two seconds ago. Your application must store the conversation locally and resend the entire `messages` history on every turn, keeping `user` and `assistant` roles strictly alternating.

- **Stateless `messages` array:** Every request carries a top-level `system` prompt (optional), `messages` (strictly alternating `user` -> `assistant` -> `user`), and execution parameters (`max_tokens`, `thinking`, `output_config`, `cache_control`).
- **API compatibility (`HTTP 400`):** Claude `4.6+` rejects trailing `assistant` prefill with `HTTP 400`, and Claude `4.7+`/`5.x` reject legacy `thinking={"type": "enabled", "budget_tokens": ...}` with `HTTP 400`—use `thinking={"type": "adaptive"}` paired with `output_config={"effort": ...}` instead. *(See [D5: Reasoning Effort & Adaptive Thinking](./D5-Model-Selection-and-Optimization.md) for effort tiers and migration rules.)*
- **Tool-use handshake:** When Claude returns `stop_reason == "tool_use"`, its `assistant` message contains one or more `tool_use` blocks, each with a unique `id`. Your code must execute those tools and send a **new `user` turn** whose `tool_result` blocks reference **every single `tool_use_id`** before any new `text` block. Dropping an ID or breaking `user`/`assistant` alternation triggers an immediate HTTP `400`. To restrict Claude to **at most one** tool call per turn when your loop cannot handle concurrent calls, set `tool_choice={"type": "auto", "disable_parallel_tool_use": True}`.
- **Content-block indexing trap:** Never assume `response.content[0]` is a `TextBlock`. With `thinking` enabled or during `tool_use`, `content[0]` may be a `ThinkingBlock` or `ToolUseBlock`—always filter by `block.type`.

```python
# Restrict Claude to at most one tool call per turn and filter blocks safely
response = client.messages.create(
    model="claude-haiku-5-5",
    max_tokens=1024,
    # disable_parallel_tool_use prevents concurrent tool_use blocks when your loop handles one at a time
    tool_choice={"type": "auto", "disable_parallel_tool_use": True},
    tools=[lookup_order_schema],
    messages=messages,
)
# Never assume response.content[0] is text or tool_use; ThinkingBlock may appear first
tool_calls = [block for block in response.content if block.type == "tool_use"]
```

#### `Anthropic` Client & `messages.create()` Parameter Reference
Every Messages API request (`client.messages.create`, `.stream`, or `.parse`) uses these core parameters:

- **`model`:** This parameter specifies the exact Claude model ID used for inference. It accepts a dated snapshot string such as `"claude-sonnet-5-5"` or `"claude-haiku-5-5"`.
- **`max_tokens`:** This parameter sets the hard ceiling on generated output tokens, including thinking tokens. It accepts a positive `int` up to `128,000` on `5.x` models.
- **`system`:** This parameter provides durable instructions, persona definitions, and schema or safety rules. It accepts a `str` or a `list[dict]` of text blocks that support `cache_control` breakpoints.
- **`messages`:** This parameter supplies the stateless conversation history in strict role alternation. It accepts a `list[dict]` alternating `"user"` and `"assistant"` turns, with no trailing assistant prefill allowed on `4.6+` or `5.x` models.
- **`tools`:** This parameter defines custom JSON-schema tools or server tools available to Claude. It accepts a `list[dict]` containing `name`, `description`, `input_schema` (with `additionalProperties: False`), and an optional `strict: True` flag.
- **`tool_choice`:** This parameter controls whether and how Claude invokes tools. It accepts `{"type": "auto"}`, `{"type": "any"}`, `{"type": "none"}`, or `{"type": "tool", "name": "..."}`, and you can add `"disable_parallel_tool_use": True` to allow at most one tool call per turn.
- **`thinking`:** This parameter enables adaptive reasoning on `4.7+` and `5.x` models. It accepts `{"type": "adaptive"}`, whereas legacy `budget_tokens` configurations return `HTTP 400` on `4.7+` and `5.x`.
- **`output_config`:** This parameter configures reasoning depth and strict JSON schema decoding. It accepts `{"effort": "low" | "medium" | "high" | "xhigh" | "max", "format": {"type": "json_schema", "schema": ...}}`.
- **`citations`:** This parameter enables span-level source citations on document-backed requests. It accepts `{"enabled": True}`, though combining it with `output_config.format` is unsupported.
- **`cache_control`:** This parameter marks a prompt-cache breakpoint in the fixed `Tools -> System -> Messages` order. It accepts `{"type": "ephemeral"}` or `{"type": "ephemeral", "ttl": "5m" | "1h"}`.

#### Why You Must Always Inspect `stop_reason` After HTTP 200
An HTTP `200 OK` only means the API server processed your request without a transport or validation error; it does **not** guarantee that Claude finished answering your question. The model can still stop early because it hit your token ceiling (`max_tokens`), paused to call a tool (`tool_use`), or triggered a safety refusal (`refusal`), so your code must always branch on `stop_reason`:

- `end_turn`: The model completed its response naturally, so your application can safely return the accumulated text to the user.
- `max_tokens`: Output hit your `max_tokens` ceiling and was truncated mid-thought, so raise `max_tokens` or paginate before trusting the output.
- `tool_use`: The model paused to request one or more tool calls. Execute them and append all matching `tool_result` blocks inside **one** `user` message immediately after the `assistant` message. Place those blocks **before** any `text` blocks. Splitting `tool_result` blocks across multiple `user` messages or placing text ahead of them returns `HTTP 400`.
- `pause_turn`: A server-side tool loop (such as web search or code execution) paused after reaching an internal turn limit. Append the `assistant` response `content` unchanged to `messages`. Then continue the loop so Claude can finish.
- `stop_sequence`: The model emitted one of your configured `stop_sequences`, which halts generation before the model reaches a natural `end_turn`.
- `refusal`: A safety classifier or policy boundary refused the request. Inspect `stop_details` (if present), discard any partial output, and surface a safe fallback message rather than retrying. **Server-side fallback trap:** The `fallbacks` parameter (`server-side-fallback-2026-07-01` beta / SDK `refusal-fallback` middleware) retries **only** on safety `refusal`—it does **not** fail over on `529 overloaded_error` or `429 rate_limit_error` (implement capacity fallbacks in your own code).
- `schema_enforcement_failed` (`5.6` Structured Outputs v2): Returned with **HTTP `200`** when `claude-opus-5-6` or `claude-sonnet-5-6` cannot satisfy a compiled JSON Schema; full generated tokens are still billed, so discard the partial output and fall back or simplify the schema rather than calling `json.loads()`.
- **Structured output edge cases:** `refusal` overrides `output_config.format` (so refused replies do not match your schema), enum values may arrive with differing capitalization (compare case-insensitively), keep Protected Health Information (`PHI`) out of compiled schema property names/enums (schemas are cached separately from messages), and include an honest escape hatch (such as `enough_data: bool` or `str | None`) so required fields do not force guessing.

```python
# INVALID: assumes HTTP 200 means a complete text reply and ignores stop_reason
# reply_text = response.content[0].text  # Crashes on ThinkingBlock and hides truncation!

# VALID: branch on stop_reason and filter blocks by type
if response.stop_reason == "tool_use":
    tool_calls = [block for block in response.content if block.type == "tool_use"]
elif response.stop_reason == "max_tokens":
    # Truncated output can produce invalid JSON or incomplete answers
    raise RuntimeError("Response truncated; increase max_tokens or paginate.")
elif response.stop_reason == "pause_turn":
    # Replay server-side tool loop turn unchanged so the API can resume
    messages.append({"role": "assistant", "content": response.content})
elif response.stop_reason == "refusal":
    handle_policy_refusal(response)
```

**Why valid is better:** Reading `response.content[0].text` crashes whenever `ThinkingBlock` is first and silently displays half-finished answers when `stop_reason == "max_tokens"`; branching on `stop_reason` and filtering by `block.type` handles truncation, tool loops, and refusals safely.

#### Guaranteed Structured Outputs via Constrained Decoding (`anthropic>=2.14.0`)
Prompting alone cannot guarantee valid JSON under complex nesting, so Structured Outputs use **constrained decoding**—the sampler masks out any token that would violate your compiled JSON Schema grammar. Setting `additionalProperties: false` on every object schema prevents the model from inventing unrequested keys, ensuring deterministic downstream parsing:

- On `client.messages.create()`, pass `output_config={"format": {"type": "json_schema", "schema": ...}}`. Every `object` node (including nested objects) must set `"additionalProperties": false`, and unsupported JSON Schema constraints (`minimum`, `maximum`, `minLength`, `maxLength`) trigger **`HTTP 400`** unless stripped into field descriptions using **`anthropic.transform_schema(schema)`**. Validate numeric ranges and string lengths deterministically in Python after parsing.
- On `client.messages.parse()` or `client.messages.stream()`, pass `output_format=YourPydanticModel` (which sets `additionalProperties: false` and transforms constraints automatically) and read `response.parsed_output`. *(See [D6: Structured Outputs & Schema Design](./D6-Prompt-and-Context-Engineering.md) for deep schema rules, optional fields, and defensive parsing.)*
- 🚨 **Verified Anthropic constraint:** `output_config={"format": ...}` is **incompatible with Citations**—combining both in the same request returns HTTP `400`. ([Structured Outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs))
- 📌 **Post-Blueprint `5.6` Delta (Dec 2026):** While `CCDV-F v1.1` targets `5.5`, `claude-opus-5-6` and `claude-sonnet-5-6` introduce Structured Outputs v2 (`stop_reason == "schema_enforcement_failed"` when the schema cannot be satisfied, which returns **HTTP `200` and bills full generated tokens** rather than rejecting pre-generation with `HTTP 400`), `thinking-display-titles-2026-12-01` (stream thinking titles), and `resumption-2026-10-08` (resumable messages). Always check `stop_reason` before parsing output or calling `json.loads()`.

```python
from pydantic import BaseModel


class Invoice(BaseModel):
    """Structured schema enforced via constrained decoding."""

    invoice_id: str
    total_usd: float


# Constrained decoding guarantees response.parsed_output matches Invoice
response = client.messages.parse(
    model="claude-haiku-5-5",
    max_tokens=512,  # Must be large enough to emit the full JSON object without truncation
    messages=[{"role": "user", "content": "Extract invoice INV-42 ($149.99)."}],
    output_format=Invoice,  # SDK compiles Invoice into output_config["format"]
)
```

#### Vision Sizing, Cropping, & Block Ordering
Claude processes images in **`28 x 28` pixel patches** (~1 token per patch) using **`ceil(w / 28) * ceil(h / 28)`**:
- **📏 Auto-downscale limit:** Long edges above **`1568px`** (or `2576px` on `4.7+`/`5.x` high-res modes) are downscaled server-side. Tiny handwritten text in a `6000 x 4000` photo can become illegible.
- **⛔ Hard HTTP `400` limit:** Any edge over **`8000px`** (or `> 2000px` in multi-image requests) is rejected with **HTTP `400`**.
- **✂️ Client-side best practice:** Pre-resize to **`<= 1568px`** on the long edge, and **crop to the region of interest** for fine handwritten text.
- **📍 Block ordering:** Always place the `image` content block **before** the question text that refers to it.

| Input Image | Patch Calculation (`ceil(w/28) * ceil(h/28)`) | Billed Image Tokens & Bandwidth Impact |
|---|---|---|
| **`4000 x 3000` raw upload** | The server auto-downscales the image to `1568 x 1176` (`56 * 42` patches). | This bills **`2,352` tokens** while wasting `~3–5 MB` of upload bandwidth with zero Optical Character Recognition (`OCR`) gain over pre-resizing. |
| **`1568 x 1176` pre-resized** | `ceil(1568/28) * ceil(1176/28)` equals `56 * 42` patches (a maximum `1568 x 1568` square is `3,136` tokens). | This bills **`2,352` tokens** with only a `~350 KB` upload and identical model detail. |

```python
image_block = {
    "type": "image",
    "source": {"type": "base64", "media_type": "image/jpeg", "data": b64_resized_bytes},
}
```

#### Prompt Caching in the Messages API
Your application may repeatedly send identical long system instructions, tool schemas, or shared policy documents. **Prompt caching** lets Anthropic's servers reuse the Key-Value (`KV`) cache from prior requests via either automatic top-level `cache_control={"type": "ephemeral"}` or explicit breakpoints in the fixed prefix order **`Tools -> System -> Messages`** (up to `4` breakpoints). Two Domain 2 gotchas: on Claude `5.5` models, prefixes shorter than **`512` tokens** silently skip caching (`cache_read_input_tokens == 0` and `cache_creation_input_tokens == 0` with **no error**), and concurrent Message Batches can take longer than `5m`, so shared batch prefixes should use **`ttl="1h"`**. Always inspect `response.usage` (`input_tokens + cache_creation_input_tokens + cache_read_input_tokens`) for accurate token accounting, and see [D5: Cost Diagnosis and Layered Prompt Caching](./D5-Model-Selection-and-Optimization.md#43-cost-diagnosis-and-layered-prompt-caching) for full multipliers.

#### Realtime Messages API vs. Message Batches API

| Dimension | Realtime Messages API | Message Batches API |
|---|---|---|
| **Latency / Service Level Agreement (`SLA`)** | Responses arrive interactively in seconds and support `SSE` streaming. | Requests run asynchronously within a **24-hour** processing window with no streaming. |
| **Scale Limits** | Each HTTP call processes a single request. | Each batch accepts up to **100,000 requests** or **256 MB**. |
| **Pricing** | Usage is billed at the standard per-token rate. | Usage receives a **50% cost discount** on input and output tokens, which stacks with prompt caching. |
| **Data Retention & Zero Data Retention (`ZDR`)** | Requests are eligible for `ZDR` agreements. | Results are retained for **29 days**, and the endpoint is **excluded from `ZDR`**. |

```python
# Message Batches API: 50% cost discount, 24h async window, 29-day retention (excluded from ZDR)
# Results are NOT guaranteed to return in request order—match each output by custom_id,
# and resubmit only expired/server-errored items (fixing invalid requests first).
batch = client.messages.batches.create(
    requests=[{
        "custom_id": "doc-001",  # Required correlation ID to match async results to inputs
        "params": {
            "model": "claude-haiku-5-5",
            "max_tokens": 512,
            "messages": [{"role": "user", "content": "..."}],
        },
    }]
)
```

([Batch Processing](https://platform.claude.com/docs/en/build-with-claude/batch-processing))

Every request inside `requests` undergoes per-item parameter validation and must specify **`max_tokens >= 1`**—setting `max_tokens: 0` (for example, to pre-warm prompt caches without output) fails validation for that `custom_id` while valid items still run. `"stream": True` is rejected on batches. Poll `processing_status == "ended"`, then fetch outputs via `client.messages.batches.results(batch_id)`—note that `errored`, `canceled`, and `expired` items are **not billed**, and because outputs do not return in request order, correlate by `custom_id` and resubmit only `expired` or fixed `errored` items.

With single-request API mechanics in place, the next question is where your application's code ends and Claude's product scaffolding begins.

---

### 4.2 Application Boundary and Surface Behavior: First-Party API vs. Managed Surfaces

A frequent source of production surprises—and `CCDV-F` exam questions—is that **different Claude surfaces wrap the model in different harnesses**, and your backend owns the **application boundary** completely. Knowing what happens automatically on a managed surface versus what your own code must enforce prevents silent regressions when moving from prototype to production:

| Surface / Runtime | Hidden Harness & Auto-Loaded Rules | Session & Schema Ownership | What Crosses the Application Boundary |
|---|---|---|---|
| **`claude.ai` / Claude Desktop** | The product injects Anthropic's system prompt, built-in web and file tools, and memory. | Anthropic manages session history and UI rendering. | User messages, uploaded files, and configured Model Context Protocol (`MCP`) connectors cross the boundary. |
| **Claude Code (`CLI` / `IDE`)** | The harness auto-loads `CLAUDE.md`, `.claude/rules/*.md`, `.claude/settings.json`, `.mcp.json` (shared `MCP` tool server configs), and built-in file and bash tools. | Claude Code manages session history, compaction, and tool approvals. | Repository files, shell outputs, and `MCP` tool payloads cross the boundary. |
| **`claude-agent-sdk`** | The SDK provides built-in tools and an agent loop, and **loads `["user", "project", "local"]` (`CLAUDE.md` and `settings.json`) by default** unless restricted or disabled via `setting_sources=[]` in `ClaudeAgentOptions`. | The SDK manages turn history (`ClaudeSDKClient`), while your code supplies hooks and schemas. | Only the `system_prompt`, tools, `setting_sources`, and `messages` you configure cross the boundary. |
| **Raw Messages API (`client.messages.create`)** | There is **zero** hidden scaffolding, zero auto-loaded `CLAUDE.md`, and zero built-in tools. | Your backend persists `messages`, enforces `output_config.format`, and runs all tools. | Only what your server explicitly serializes into `system`, `messages`, `tools`, and `files` crosses the boundary. |

Three boundary rules govern almost every Domain 2 surface and schema question:
- **Explicit Boundary Control in Backend Services:** A browser Single-Page Application (`SPA`) or mobile client must **never** hold `x-api-key` or call `POST /v1/messages` directly. Route requests through your server-side backend, which injects credentials from a secrets manager, strips untrusted client-supplied `system` overrides, and loads workspace rules (such as `.claude/rules/style.md`) from disk if needed. Remember that `CLAUDE.md` is delivered as a **`user` message** after `system` (lower priority than `system`), and the Agent SDK uses a **minimal tool-calling system prompt** by default unless the `claude_code` preset is requested.
- **Schema & Multi-User Session Boundaries:** When moving a workflow from Claude Code or `claude.ai` into an automated microservice, persist normalized turn history in your own database keyed by **`(tenant_id, user_id, conversation_id)`** derived from verified login (with scheduled deletion), and enforce `output_config={"format": ...}` or `.parse(output_format=...)` at the API boundary. In multi-user `claude-agent-sdk` services, never use `continue_conversation=True` (which resumes the host's most recent session regardless of user); always isolate and pass `resume=session_id` per authenticated user.
- **`Anthropic()` vs. `AsyncAnthropic()`:** Use synchronous `Anthropic()` in Command-Line Interface (`CLI`) scripts, batch workers, or standard threaded web handlers. In asynchronous services (`FastAPI`, `aiohttp`, or `asyncio` worker pools), always use `AsyncAnthropic()` with `await` / `async with client.messages.stream(...)` so network Input/Output (`I/O`) never blocks the event loop.

```python
from pathlib import Path
from anthropic import AsyncAnthropic


async def handle_support_request(user_query: str, session_history: list[dict]) -> str:
    """Load workspace rules explicitly and call the raw Messages API asynchronously."""
    # Raw Messages API does not auto-load CLAUDE.md or .claude/rules/; read them explicitly
    style_rules = Path(".claude/rules/style.md").read_text(encoding="utf-8")
    # Use AsyncAnthropic in async services so network I/O never blocks the event loop
    client = AsyncAnthropic()  # Reads ANTHROPIC_API_KEY from server environment
    messages = [*session_history, {"role": "user", "content": user_query}]
    response = await client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=512,
        system=style_rules,
        messages=messages,
    )
    # Filter by block.type because ThinkingBlock may precede TextBlock
    return "".join(block.text for block in response.content if block.type == "text")
```

> **Exam Perspective:** Suppose a scenario says *"A prompt worked in Claude Code but ignores coding standards when called from a Python microservice."* The root cause is that the raw Messages API does not auto-load `CLAUDE.md` or `.claude/rules/`. Your backend must load and pass them explicitly.

Once your backend boundary is cleanly separated from client surfaces, you need to govern prompts, schemas, and model versions across environments.

---

### 4.3 Configuration and SDLC Integration: Versioning Prompts, Schemas, and Model Pins

Treat prompts, tool schemas, `CLAUDE.md`, `settings.json`, and plugin manifests with the same rigor as application code across your Software Development Life Cycle (`SDLC`):

1. **Isolate `dev` / `staging` / `prod` Environments & Pin Model Snapshots:** Maintain separate workspaces, API keys, and spend caps per environment so runaway `dev` tests cannot exhaust `prod` rate limits or budgets. Pin exact model snapshot IDs in `staging` and `prod` (for example, tracking retirements such as **`claude-sonnet-4-5-20250929` retired on `2026-11-30`**) rather than relying on unpinned floating aliases in schema-sensitive pipelines.
2. **Version Workspace Configs & Prompts in Git:** Store `CLAUDE.md`, `.claude/settings.json`, `.mcp.json` (with `${ENV_VAR}` placeholders), and `.claude-plugin/plugin.json` alongside your prompt templates and tool JSON schemas in Git, keeping personal overrides in `.claude/settings.local.json`.
   - Pin plugin `dependencies` (such as `~1.4.0`) and set `extraKnownMarketplaces` `autoUpdate` to `false` to prevent silent plugin drift. Remember that `model` in `.claude/settings.json` is only a default: users can still run `/model` unless restricted by Managed `availableModels`.
   - Use `claude -p --bare` in `CI` to skip `CLAUDE.md`, hooks, and plugins, or run `/status` and `/context all` locally to inspect loaded settings. Note that short aliases (`sonnet`, `opus`, `haiku`) move over time and differ by provider (for example, `sonnet` on the first-party API versus Bedrock), and pinning weights does not freeze surrounding safety classifiers or routing. For full `CLAUDE.md` hierarchy, permission precedence, and plugin installation mechanics in `CI`, see [D3: Claude Code](./D3-Claude-Code.md).
3. **Gate Merges in Continuous Integration / Continuous Deployment (`CI/CD`):** Run deterministic `unittest` schema and tool checks on every Pull Request (`PR`). Add deprecated-parameter linters to catch legacy `thinking={"type": "enabled", "budget_tokens": ...}` or trailing `assistant` prefill before `5.x` upgrades. Run headless `claude -p "..." --permission-mode dontAsk` checks too (`-p` runs non-interactively and `dontAsk` auto-denies unapproved tools so jobs never hang), then run golden regression evaluations before promoting through `dev`, `staging`, and canary `prod`.

| Configuration Change | Effect on Local Dev | Effect on Headless `CI` | Effect on Staging / Prod Microservice |
|---|---|---|---|
| **Edit `CLAUDE.md` or `.claude/rules/`** | Claude Code loads the updated rules automatically on the next session. | Headless `claude -p` loads the updated rules automatically in `CI`. | The change has **no effect** unless your backend explicitly reads those files from disk. |
| **Edit `.claude/settings.json` (e.g., `allow`/`deny` or hooks)** | This changes permissions and hooks for all teammates after `git pull`. | Rules are enforced in `CI`, though `auto` and `bypassPermissions` are ignored in repository `settings.json`. | This has **no effect** on raw Messages API services; `claude-agent-sdk` loads it by default unless `setting_sources` excludes `"project"`. |
| **Update `.claude-plugin/plugin.json` or `.mcp.json`** | This updates shared skills, hooks, and `MCP` servers for all plugin consumers. | The change breaks `CI` immediately if a required `${ENV_VAR}` or `MCP` dependency is missing. | This has **no effect** unless the production runtime connects to the same `MCP` server. |
| **Bump pinned `model` ID (e.g., `4.5` -> `5.5`)** | Developers see an immediate behavior shift if their local config uses the same pin. | The bump triggers golden-evaluation and deprecation gates on the `PR`. | The bump can trigger **`HTTP 400`** if legacy `budget_tokens` or assistant prefill remain in requests. |

> **Exam Perspective:** When a question asks how a configuration change affects each environment, trace **which runtime actually reads that artifact**. `CLAUDE.md`, `.claude/settings.json`, and plugins govern Claude Code, and they govern `claude-agent-sdk` by default (unless `setting_sources` excludes `"project"`). Also watch for shell environment overrides: an exported `ANTHROPIC_MODEL` environment variable beats the model configured in `settings.json`, so unset it when a repository's model pin appears to be ignored. Raw Messages API microservices are governed solely by your backend code, environment variables, and pinned `model` IDs.

Even with clean `CI/CD` gates, live network calls and multi-cloud deployments will encounter transient failures, large files, and provider-specific caps.

---

### 4.4 Integration Resilience, Files API, & Cloud Parity

The official Python SDK (`anthropic>=2.14.0`) defaults to **`max_retries=2`** and **`timeout=600.0`** seconds (retrying `408`, `409`, `429`, `>= 500`, timeouts, and connection errors automatically—never `400`—and sending **no** `Idempotency-Key` header on `/v1/messages`). **Two critical resilience traps:** (1) wrapping SDK `max_retries=2` inside an outer 6-attempt loop multiplies into `6 × 3 = 18` requests (set `max_retries=0` on the client when using an outer loop), and (2) `600s × 3` attempts can hang a worker for **30 minutes** (the Python SDK also raises client-side before sending a non-streaming request expected to exceed ~10 minutes; log a `job_id` before calling because timeouts have no `request_id`). Custom retry wrappers must distinguish permanent client/policy errors from transient capacity errors:

- **`400 BadRequestError`:** This status indicates an invalid request payload, such as sending `budget_tokens` on `4.7+` or `5.x` models, trailing assistant prefill on `4.6+`, an image exceeding `8000px`, `output_config.format` combined with Citations, untransformed `minimum` or `minLength` keywords, or an unsupported cloud feature. **Do not retry**; fix the request construction and alert engineering.
- **`401` / `403`:** These statuses indicate an invalid API key or insufficient workspace permissions. **Do not retry**; rotate or fix the credentials and verify the workspace role.
- **`404 NotFoundError`:** This status indicates a missing resource or a **retired model snapshot** (such as `claude-sonnet-4-5-20250929` after `2026-11-30`). **Do not retry**; update the pinned model ID or resource identifier.
- **`413 Request Too Large`:** This status indicates that the request payload exceeded the endpoint size ceiling. **Do not retry**; chunk inputs, trim attachments, or offload large files through the first-party Files API.
- **`429 RateLimitError` / `EnforcedSpendLimitReachedError`:** A `429` indicates either a transient Requests Per Minute (`RPM`), Input Tokens Per Minute (`ITPM`), or Output Tokens Per Minute (`OTPM`) burst (`rate_limit_error`), **`429 ramp_limit_exceeded`** (a workspace traffic ramp ceiling—wait and increase traffic gradually), or a hard workspace spend cap (`enforced_spend_limit_reached`, raised as `anthropic.EnforcedSpendLimitReachedError`—a subclass of `RateLimitError` that must be caught **before** `RateLimitError`, whereas self-configured spend limits return `HTTP 400`). Retry with exponential backoff and jitter **only** for transient rate limits (honoring `Retry-After`), and **halt and alert immediately** on `EnforcedSpendLimitReachedError`.
- **`500 api_error` & `529 overloaded_error` / mid-stream `error`:** These errors indicate transient server faults or upstream capacity saturation. Retry with exponential backoff and jitter (or fail over to a secondary model or region), unless the response explicitly suppresses retries.
- **Response Headers (`x-should-retry` & `Retry-After`) and Policy `refusal`:** Error responses may include **`x-should-retry`** (`"true"` or `"false"`) alongside **`Retry-After`**. Always honor `x-should-retry: false` by **halting retries immediately** (even on `500 api_error`), and honor `Retry-After` plus `x-should-retry: true` with jittered backoff on `429 rate_limit_error`, `500`, and `529 overloaded_error`. Likewise, an HTTP `200` response ending with `stop_reason == "refusal"` is a non-retryable policy boundary.
- **`APITimeoutError`:** This exception indicates that the request exceeded the configured client timeout. Retry idempotent calls with bounded backoff, and enable `stream=True` for long outputs.

([Rate Limits](https://platform.claude.com/docs/en/api/rate-limits))

**Streaming Event & Terminal-Event Defects:** Check three invariants whenever streaming output truncates or crashes:
1. **Wait for `message_stop`:** Accumulate `content_block_delta` chunks until `message_stop`, never exiting on `content_block_stop` (which only closes one block such as `thinking` at `index=0`).
2. **Buffer `input_json_delta` by block `index`:** Concatenate `partial_json` fragments per block `index` and call `json.loads()` only after that block's `content_block_stop` (never per chunk, as early fragments can form incomplete valid JSON).
3. **Read `message_delta` `stop_reason`, skip `ping`/unknown events, and handle mid-stream `APIStatusError`:** `ping` events can appear anywhere in a stream and future event types may be added, so skip unrecognized events safely. Treat any mid-stream `event: error` (`overloaded_error`, `529`) as a failed request even after an initial `HTTP 200`—in the SDK, a mid-stream `error` raises **`APIStatusError` with status `200` or missing**, so `except RateLimitError:` or `except OverloadedError:` **never catches it** (inspect `e.type` instead). To recover from a mid-stream drop, either discard and retry or resume by placing partial text in a **`user` message** (never concatenate a full retry, and `thinking`/`tool_use` blocks cannot be partially recovered).

```python
# INVALID: stops on content_block_stop (truncates multi-block output) and retries spend caps
if event.type == "content_block_stop":
    break
if isinstance(err, RateLimitError):
    return "retry_with_backoff"

# VALID: wait for message_stop, read message_delta.delta.stop_reason, and halt on spend cap
if event.type == "message_delta":
    stop_reason = event.delta.stop_reason
elif event.type == "message_stop":
    break
if "enforced_spend_limit_reached" in str(err):
    raise err
```

**Why valid is better:** Waiting for `message_stop` prevents truncating multi-block responses after an initial `ThinkingBlock`, while halting on `enforced_spend_limit_reached` avoids futile retry storms. *(See [Example 2](#example-2-production-sse-stream-handler--error-classifying-retry-wrapper) for the full production retry wrapper.)*

#### Files API (`file_id` Semantics), Multi-Format Ingestion & Cloud-Provider Parity
When an application asks multiple follow-up questions about the same large PDF, image, or plain-text file, re-sending base64 bytes on every turn wastes upload bandwidth and slows down requests. On the **first-party Anthropic API**, the **Files API is Generally Available (`GA`, up to `500 MB`)** via `client.files.upload()` without a beta header (the older `files-api-2025-04-14` beta returns legacy response shapes), letting you upload once and reference `file_id` across subsequent turns.

> **🔐 What `file_id` Is (and Is Not)**
> `file_id` is an **opaque, workspace-scoped server reference** (up to `500 MB` on the `1P` Files API)—not a local path or Uniform Resource Locator (`URL`). Python's `open()` and shell tools cannot read it, and it works only inside first-party Anthropic Messages API `document`, `image`, or `container_upload` blocks in the same workspace. Never accept raw `file_id` values from a browser or untrusted client, because doing so creates an Insecure Direct Object Reference (`IDOR`) vulnerability; always map client-facing document or session identifiers to their `file_id` server-side so users cannot access another tenant's uploaded files.

```python
uploaded = client.files.upload(file=("contract.pdf", pdf_bytes, "application/pdf"))
doc_block = {"type": "document", "source": {"type": "file", "file_id": uploaded.id}}
client.files.delete(uploaded.id)  # Clean up workspace-scoped file after processing
```

- **PDF (`application/pdf`):** Use `{"type": "document", "source": {"type": "file", "file_id": ...}}` with the Files API. Sending payloads over `32 MB` inline on Bedrock or Vertex AI, or exceeding `100` visual pages on Vertex AI, triggers an error or truncation. **Gotchas:** Password-protected/encrypted PDFs fail, uploaded files can expire (causing `404` later), and **dense PDFs under the page limit can still overflow the context window** (split into sections). Use the Files API on the first-party Anthropic API (up to `500 MB`), or split and pre-extract pages on Bedrock or Vertex AI.
- **Images (`image/png`, `image/jpeg`, `image/webp`):** Use `{"type": "image", "source": {"type": "file", "file_id": ...}}` with images resized to `<= 1568px` on the long edge. Placing an `image/png` `file_id` inside a `"type": "document"` block or exceeding `8000px` per edge triggers `HTTP 400`. Match `"type": "image"` to image MIME types and downscale edges before uploading.
- **Plain Text / Markdown (`text/plain`):** Use `{"type": "document", "source": {"type": "file", "file_id": ...}}` or inline `<document>` text. Assuming a `file_id` works across different workspaces or passing a `file_id` to Python's `open()` fails immediately. Upload the file inside the target workspace and keep `file_id` strictly inside API `source` blocks.
- **Unsupported Office Binary (`.docx`, `.xlsx`, `.pptx`):** Pre-extract text or tables, or convert the file to PDF before calling `client.files.upload()`. Uploading raw `.xlsx` or `.docx` files directly into `document` blocks triggers `400 invalid file type`. Convert Office documents to `text/plain`, `application/json`, or `application/pdf` in Python first.
- **Data Analysis Files (`.csv`, tabular exports):** Pass the `file_id` inside a **`container_upload`** block with code execution enabled (**never** inside a `document` block). Sending a `.csv` file in a `document` block triggers `400 invalid file type`, or forces the model to estimate arithmetic instead of computing it. Use `container_upload` with code execution to compute exact totals, or send small `.csv` files as `text/plain` when only reading is needed.

([Vision & PDF Support](https://platform.claude.com/docs/en/build-with-claude/pdf-support))

If you deploy on **Amazon Bedrock**, **Google Vertex AI**, or **Microsoft Foundry**, check feature parity carefully before writing code:

| Capability | First-Party Anthropic API | Amazon Bedrock / Google Vertex AI | Microsoft Foundry |
|---|---|---|---|
| **Files API (`500 MB`)** | The `GA` Files API (`client.files.upload()`) is supported. | The Files API is not supported, so use inline payloads or cloud-bucket references instead. | Calling the Files API **returns `400`** because it is unsupported. |
| **Inline PDF / Document Cap** | Inline PDFs support up to `128 MB` and up to `600` pages on 1M-context models (`100` on 200K). | Payloads are capped at **`~32 MB`**, and Vertex AI caps requests at **`100` visual pages**. | Standard inline limits apply, so verify the model-specific cap before deploying. |
| **Agent Skills / Dynamic Filtering / Programmatic Tool Calling** | All three capabilities are supported. | Verify per-feature General Availability (`GA`) status on each provider. | Microsoft Foundry **returns `400`** on the Files API, Agent Skills, dynamic filtering, and programmatic tool calling. |

> **Exam Perspective:** In Domain 2 debugging items, always check three things first. (1) Does the streaming loop wait for `message_stop` and read `message_delta.stop_reason`? (2) Does the retry handler halt on `400` and `429 enforced_spend_limit_reached`? (3) Does the code attempt the `1P` Files API (`client.files.upload()`) or `file_id` on Bedrock, Vertex AI, or Microsoft Foundry?

With the full API contract, surface boundaries, `SDLC` controls, and cloud parity limits established, let us translate these rules into runnable Python `3.12+` code.

---

## 5. Progressive Worked Examples (Python 3.12+)

With those API mechanics, surface boundaries, and cloud parity limits in mind, let us put them into practice with three Python examples. First is a minimal structured-output call, followed by a resilient synchronous streaming handler. Third is an `AsyncAnthropic` async stream with `response.usage` token accounting, plus a secondary TypeScript parity reference.

### Hands-On Labs: Streaming, Structured Outputs, and Batch API Exercises

- **Lab Notebook:** [`D2-Applications-and-Integration-Practice.ipynb`](../Notebooks/D2-Applications-and-Integration-Practice.ipynb)
  - **Prerequisites:** This lab requires Python `3.12+`, `anthropic>=2.14.0`, and `python-dotenv`. **Part 1** runs real live API `stream()` and `parse()` calls first when `ANTHROPIC_API_KEY` is set (and skips safely otherwise), while **Part 2** runs **100% offline** at the end.
  - **Expected Outcomes:** You will run live streaming and `.parse()` checks (Part 1), then offline (Part 2 Steps `2.1–2.11`) parse multi-block `SSE` streams without `content_block_stop` truncation, run `AsyncAnthropic` streaming with `response.usage` token accounting, validate `output_config.format` schemas, classify retryable `429`/`529` errors against `400` and `enforced_spend_limit_reached`, and pass all `unittest` checks.

### Example 1: Minimal Hello World (`messages.parse()` With Adaptive Thinking & Structured Output)

This minimal script uses `anthropic>=2.14.0` to extract a strict Pydantic schema using `output_format=` on `.parse()` alongside `thinking={"type": "adaptive"}` and `output_config={"effort": "low"}` (never `budget_tokens` on `5.x`).

```python
from pydantic import BaseModel
from anthropic import Anthropic


class InvoiceSummary(BaseModel):
    vendor: str
    total_usd: float
    requires_review: bool


def extract_invoice(raw_text: str) -> InvoiceSummary:
    """Extract structured invoice fields using adaptive thinking and .parse()."""
    client = Anthropic()
    response = client.messages.parse(
        model="claude-haiku-5-5",
        # Size max_tokens generously because adaptive thinking tokens count toward max_tokens
        max_tokens=2048,
        thinking={"type": "adaptive"},
        output_config={"effort": "low"},  # Never send budget_tokens on 4.7+/5.x
        output_format=InvoiceSummary,
        messages=[{"role": "user", "content": f"Extract invoice:\n<document>{raw_text}</document>"}],
    )
    if response.stop_reason != "end_turn" or response.parsed_output is None:
        raise RuntimeError(f"Extraction did not finish cleanly (stop_reason={response.stop_reason}).")
    return response.parsed_output
```

#### Sample Non-Streaming Response Message (`ParsedMessage`)

When `client.messages.parse()` (or `client.messages.create()`) returns HTTP `200`, notice that `content[0]` is a `thinking` block rather than `text` (on Claude `5.5`, adaptive thinking is on by default and `thinking` is empty unless `display="summarized"` is requested, while `signature` is populated and reasoning tokens still bill toward `max_tokens`), and `usage` separates uncached and cached input tokens:

```json
{
  "id": "msg_01K4...",
  "stop_reason": "end_turn",
  "content": [
    {"type": "thinking", "thinking": "", "signature": "ErUBCkYI..."},
    {"type": "text", "text": "{\"vendor\":\"Acme Cloud Inc.\",\"total_usd\":1250.0,\"requires_review\":true}"}
  ],
  "parsed_output": {"vendor": "Acme Cloud Inc.", "total_usd": 1250.0, "requires_review": true},
  "usage": {"input_tokens": 185, "cache_creation_input_tokens": 0, "cache_read_input_tokens": 0, "output_tokens": 74}
}
```

✅ **Why this works:** `.parse(output_format=InvoiceSummary)` merges `output_format` into `output_config["format"]` alongside `effort` under the hood, enforces the schema via constrained decoding, and populates `.parsed_output` directly. Always verify `response.stop_reason == "end_turn"` before trusting `response.parsed_output`.

### Example 2: Production `SSE` Stream Handler + Error-Classifying Retry Wrapper

This production pattern combines two critical Domain 2 skills:
1. You will consume a live `SSE` stream without stopping early on `content_block_stop`, waiting instead for `message_stop` and reading `stop_reason` from `message_delta`.
2. You will classify `429 RateLimitError` responses so transient `RPM`, `ITPM`, or `OTPM` bursts retry with jitter, while `enforced_spend_limit_reached` and `400` errors fail fast.

```python
import random
import time
from typing import Any
from anthropic import Anthropic, APIStatusError, APITimeoutError, EnforcedSpendLimitReachedError, RateLimitError

# Reference SSE parser source is available in the GitHub repository.


def _should_suppress_retry(exc: BaseException) -> bool:
    """Return True when the response header explicitly disables retries."""
    headers = getattr(getattr(exc, "response", None), "headers", None) or {}
    return str(headers.get("x-should-retry", "")).lower() == "false"


def _retry_delay_seconds(exc: BaseException | None, attempt: int) -> float:
    """Honor numeric Retry-After when present; otherwise use jittered exponential backoff."""
    headers = getattr(getattr(exc, "response", None), "headers", None) or {}
    raw_after = headers.get("retry-after") or headers.get("Retry-After")
    if raw_after is not None:
        try:
            return max(0.0, float(raw_after))
        except ValueError:
            pass
    return min(16.0, (2 ** (attempt - 1)) + random.uniform(0.0, 0.5))


class _RetryableStreamError(RuntimeError):
    """Raised for transient mid-stream SSE errors so partial buffers are discarded and retried."""


def call_with_resilience(
    client: Anthropic, messages: list[dict[str, Any]], max_attempts: int = 4
) -> tuple[str, str | None]:
    """Stream a Messages API call with domain-accurate retry classification.

    Requires client = Anthropic(max_retries=0) so SDK retries do not multiply
    with this outer loop (4 attempts * 3 SDK tries = 12 requests).
    """
    for attempt in range(1, max_attempts + 1):
        text_chunks: list[str] = []
        stop_reason: str | None = None
        saw_message_stop = False
        last_exc: BaseException | None = None
        try:
            with client.messages.stream(model="claude-haiku-5-5", max_tokens=1024, messages=messages) as stream:
                for event in stream:
                    if event.type == "content_block_delta" and event.delta.type == "text_delta":
                        text_chunks.append(event.delta.text)
                    elif event.type == "message_delta":
                        stop_reason = getattr(event.delta, "stop_reason", None)
                    elif event.type == "message_stop":
                        saw_message_stop = True
                    elif event.type == "error":
                        # Convert transient mid-stream SSE errors so this loop discards partial text and retries
                        err_type = getattr(event.error, "type", "")
                        if err_type in ("overloaded_error", "rate_limit_error", "api_error"):
                            raise _RetryableStreamError(f"Transient mid-stream SSE error: {event.error}")
                        raise RuntimeError(f"Non-retryable mid-stream SSE error: {event.error}")
            if not saw_message_stop:
                raise _RetryableStreamError("Stream ended before message_stop terminal event.")
            return "".join(text_chunks), stop_reason
        except EnforcedSpendLimitReachedError as exc:
            # Subclass of RateLimitError: must be caught BEFORE RateLimitError so spend caps halt immediately
            raise RuntimeError("Workspace spend limit reached; halting retries.") from exc
        except (_RetryableStreamError, RateLimitError, APITimeoutError) as exc:
            if _should_suppress_retry(exc) or attempt == max_attempts:
                raise
            last_exc = exc
        except APIStatusError as exc:
            # Mid-stream SDK errors can surface as APIStatusError with status 200 or None
            body = str(getattr(exc, "body", "") or exc).lower()
            is_transient_stream = exc.status_code in (200, None) and (
                "overloaded_error" in body or "rate_limit_error" in body or "api_error" in body
            )
            is_transient_http = exc.status_code in (500, 502, 503, 529)
            if _should_suppress_retry(exc) or not (is_transient_http or is_transient_stream) or attempt == max_attempts:
                raise
            last_exc = exc
        time.sleep(_retry_delay_seconds(last_exc, attempt))
    raise RuntimeError("Unreachable retry loop exit.")
```

✅ **Why this works:**
- Pass `Anthropic(max_retries=0)` so SDK retries never multiply this outer loop (`4 × 3 = 12` calls).
- Text is accumulated across all content blocks until `message_stop`, `stop_reason` is captured from `message_delta`, and transient mid-stream SSE errors discard partial buffers and retry cleanly (including when the SDK surfaces them as `APIStatusError` with status `200` or `None`).
- `400 BadRequestError`, `401`, `403`, `x-should-retry: false`, and `enforced_spend_limit_reached` fail immediately without wasting quota or causing a retry storm.
- Transient `429`, `529`, and timeouts honor `Retry-After` when present and otherwise back off exponentially with random jitter.

#### Sample Full `SSE` Wire Sequence & Multi-Turn Parsing Checklist

In streaming mode, **a full response is defined by reaching `message_stop` without a mid-stream `event: error`**, after collecting `stop_reason` from `message_delta`. Here is what arrives on the wire for a two-block (`thinking` + `text`) response:

```text
event: message_start
data: {"type":"message_start","message":{"id":"msg_01S9","role":"assistant","usage":{"input_tokens":140}}}

event: content_block_start
data: {"type":"content_block_start","index":0,"content_block":{"type":"thinking","thinking":""}}
event: content_block_delta
data: {"type":"content_block_delta","index":0,"delta":{"type":"thinking_delta","thinking":"Checking retry rules..."}}
event: content_block_stop
data: {"type":"content_block_stop","index":0}    <-- Block 0 ended; stream is NOT finished!

event: content_block_start
data: {"type":"content_block_start","index":1,"content_block":{"type":"text","text":""}}
event: content_block_delta
data: {"type":"content_block_delta","index":1,"delta":{"type":"text_delta","text":"Retry transient 429s with jitter."}}
event: content_block_stop
data: {"type":"content_block_stop","index":1}

event: message_delta
data: {"type":"message_delta","delta":{"stop_reason":"end_turn"},"usage":{"output_tokens":42}}

event: message_stop
data: {"type":"message_stop"}    <-- Terminal event: full response is complete
```

**What to check when parsing responses or managing a multi-turn session:**
1. **Terminal boundary:** Never break on `content_block_stop`; require `message_stop` (and discard partial buffers if `event: error` arrives).
2. **`stop_reason` branching:** Read `stop_reason` from `message_delta` (streaming) or `response.stop_reason` (non-streaming). Only `"end_turn"` means Claude finished normally; `"tool_use"` requires executing tools and sending a `user` turn with `tool_result` blocks, `"pause_turn"` requires replaying the assistant turn unchanged, and `"max_tokens"` signals truncation.
3. **Multi-turn alternation & IDs:** Keep `messages` strictly alternating (`user -> assistant -> user`), preserve `ThinkingBlock` objects verbatim, and answer **every** `tool_use_id` in the immediate next `user` turn before any `text` block.
4. **Full token accounting & `429` body inspection:** Sum `usage.input_tokens`, `cache_creation_input_tokens`, and `cache_read_input_tokens` to measure total prompt size. On HTTP `429`, inspect `error.type`—retry `"rate_limit_error"` with jittered backoff, but **halt immediately** on `"enforced_spend_limit_reached"`. On `schema_enforcement_failed` (`HTTP 200`, billed), check `stop_reason` before calling `json.loads()`.

### Example 3: `AsyncAnthropic` Async Streaming & `response.usage` Token Accounting

In asynchronous services (such as `FastAPI` or `asyncio` workers), use `AsyncAnthropic` and `async with client.messages.stream(...)` so network I/O never blocks the event loop. After `message_stop`, inspect `final_msg.usage` to account for **both** uncached and cached input tokens (`input_tokens`, `cache_creation_input_tokens`, and `cache_read_input_tokens`) alongside `output_tokens`.

```python
from anthropic import AsyncAnthropic


async def stream_and_account_usage(prompt: str) -> dict[str, int | str | None]:
    """Stream text asynchronously and sum uncached plus cached input tokens."""
    client = AsyncAnthropic()
    chunks: list[str] = []
    async with client.messages.stream(
        model="claude-haiku-5-5",
        max_tokens=512,
        messages=[{"role": "user", "content": prompt}],
    ) as stream:
        async for text in stream.text_stream:
            chunks.append(text)
        final_message = await stream.get_final_message()  # Waits for message_stop

    usage = final_message.usage
    cache_write = getattr(usage, "cache_creation_input_tokens", 0) or 0
    cache_read = getattr(usage, "cache_read_input_tokens", 0) or 0
    return {
        "text": "".join(chunks),
        "stop_reason": final_message.stop_reason,
        "total_input_tokens": usage.input_tokens + cache_write + cache_read,
        "output_tokens": usage.output_tokens,
    }
```

✅ **Why this works:** `stream.text_stream` yields text deltas asynchronously. Calling `await stream.get_final_message()` ensures the terminal `message_stop` event arrived and returns the complete `usage` object.

🔗 **Cross-reference:** See [Domain 5 (`D5-Model-Selection-and-Optimization.md`)](./D5-Model-Selection-and-Optimization.md) for layered prompt caching economics. That guide covers `Tools -> System -> Messages` order, `1.25x`/`2x` write vs. `0.1x`/`0.05x` read multipliers, and minimum token floors.

<details>
<summary>TypeScript (<code>@anthropic-ai/sdk</code>) Streaming Parity (Secondary Reference)</summary>

While Python `3.12+` is the primary language for this curriculum, polyglot teams using TypeScript (`@anthropic-ai/sdk`) follow the exact same `SSE` lifecycle:

```typescript
import Anthropic from "@anthropic-ai/sdk";

const client = new Anthropic(); // Reads ANTHROPIC_API_KEY from environment

const stream = client.messages.stream({
  model: "claude-haiku-5-5",
  max_tokens: 512,
  messages: [{ role: "user", content: "Summarize HTTP 429 retry rules." }],
});

// Stream incremental text deltas without blocking on full completion
stream.on("text", (textDelta) => process.stdout.write(textDelta));
// Wait for message_stop via finalMessage() to read complete stop_reason and usage
const finalMessage = await stream.finalMessage();
console.log("\nstop_reason:", finalMessage.stop_reason, "usage:", finalMessage.usage);
```

</details>

Having seen how these patterns look in working code, let us distill them into fast decision rules for selecting the right API mode under changing production constraints.

---

## 6. Decision Frameworks & Constraint-Flip Scenarios

When evaluating an integration question, identify the **binding constraint** first so you can pick the right endpoint and architecture. Use the Realtime Messages API when latency must stay under `5s` or when a Zero Data Retention (`ZDR`) contract applies, because the Message Batches API retains results for 29 days. Choose the Message Batches API (`50%` cost discount) for offline jobs up to `100K` requests and `256 MB` when `ZDR` is not required. For PDFs over `32 MB`, use the `GA` Files API (`client.files.upload()`) on the first-party Anthropic API, or chunk them before sending on Amazon Bedrock, Google Vertex AI, and Microsoft Foundry. Trace how one changed requirement flips the architecture:

### Constraint-Flip Scenarios: How Latency, Volume, or ZDR Flips the Integration

1. **Flip 1 — Urgent Interactive to Nightly Bulk:**
   *If* a document-classification pipeline shifts from a 3-second user-facing `UI` to an overnight 80,000-document backfill without `ZDR`, change modes. **Flip from the Realtime API to the Message Batches API** to cut token costs by **50%**.
2. **Flip 2 — Overnight Batch to Strict `ZDR` Healthcare:**
   *If* that same 80,000-document nightly job requires a strict Zero Data Retention (`ZDR`) compliance contract, **flip back to the Realtime Messages API**. Use rate-paced concurrency instead. Message Batches retain results for 29 days and are excluded from `ZDR`.
3. **Flip 3 — Single-Turn Text to `tool_use` Loop:**
   *If* `message_delta` reports `stop_reason == "tool_use"` instead of `"end_turn"`, **do not return the partial text as final**—execute every requested `tool_use` block and send a new `user` turn with matching `tool_result` blocks.
4. **Flip 4 — First-Party API to Vertex AI (`50 MB` PDF):**
   *If* a workflow sending `50 MB` inline PDFs moves from the first-party Anthropic API to Google Vertex AI, **split or pre-extract the PDF**. Vertex enforces a **`32 MB` / `100` visual page** ceiling and does not support the `500 MB` Files API.

### Exam-Day Scenario-to-Action Triage

| Exam Scenario Clue | Exact `v1.1` Engineering Direction |
|---|---|
| Overnight `80,000`-doc job with no `ZDR` requirement. | Use the **Message Batches API** for a `50%` token cost discount. |
| Bulk job has a strict Zero Data Retention (`ZDR`) contract. | Stay on the **Realtime Messages API** with rate-paced concurrency (Batches retain 29 days). |
| Stream exits early after the first text or `thinking` block. | Treat **`message_stop`** (not `content_block_stop`) as terminal and read `message_delta` `stop_reason`. |
| `stop_reason == "tool_use"` returned instead of `"end_turn"`. | Execute all requested `tool_use` blocks and send a new `user` turn with `tool_result` blocks. |
| `HTTP 429` JSON body shows `enforced_spend_limit_reached`. | **Halt and alert immediately**; do not retry a hard billing stop. |
| Transient `429` rate limit or `529` overloaded error. | Retry with **exponential backoff and jitter** (respecting `Retry-After` if present). |
| `50 MB` PDF needs ingestion on Bedrock, Vertex, or Foundry. | **Split or pre-extract** the PDF (`32 MB` / `100` visual page limit; the Files API is `1P`-only). |
| Need exact `CLAUDE.md` / `settings.json` / `CI` impact across envs. | Audit configuration precedence and **pin model versions** before promoting changes. |

When those architectural boundaries are misconfigured or violated at runtime, they surface as predictable HTTP and streaming failure modes.

---

## 7. Failure Modes & Troubleshooting

Most Domain 2 exam debugging questions show a realistic error log or truncated UI output. Use the troubleshooting list below to connect each symptom directly to the integration defect behind it.

- **UI shows only thinking or first sentence and stops early:**
  - **Cause:** The `SSE` handler breaks on `content_block_stop` instead of waiting for `message_stop`.
  - **Evidence:** The `SSE` event log shows an `index=0` `content_block_stop` event arriving before `index=1`.
  - **Diagnosis:** The client exited on a block boundary rather than the message boundary.
  - **Fix:** Accumulate all content blocks until `message_stop`, and read `stop_reason` from `message_delta`.
  - **Exam trap:** Avoid treating `content_block_stop` as the end of the entire stream.
- **Model stops mid-workflow or returns raw tool-call JSON to the user:**
  - **Cause:** The application treats `tool_use` blocks as ordinary text instead of executing the requested tools and returning `tool_result` blocks.
  - **Evidence:** The response shows `stop_reason == "tool_use"` with `content` blocks of `type: "tool_use"`.
  - **Diagnosis:** The application never executed the requested tool loop.
  - **Fix:** Branch on `stop_reason == "tool_use"`, execute every requested tool, and send a new `user` turn containing matching `tool_result` blocks.
  - **Exam trap:** Do not return a partial `text` block as final or ignore `tool_use` blocks.
- **`400 BadRequestError` on multi-turn tool-use follow-up:**
  - **Cause:** The request breaks strict `user` and `assistant` alternation or drops a matching `tool_use_id` in `tool_result`.
  - **Evidence:** The `messages` array shows consecutive same-role turns or a missing `tool_use_id`.
  - **Diagnosis:** The conversation history has invalid turn alternation or an orphaned `tool_use` ID.
  - **Fix:** Preserve strict `user` -> `assistant` -> `user` order, and include a `tool_result` for **every** `tool_use_id` before any `text` block.
  - **Exam trap:** Never send a new `user` text prompt while a `tool_use_id` from the prior turn remains unanswered.
- **Retry storm on `429` that never recovers:**
  - **Cause:** The retry wrapper retries all `RateLimitError` exceptions, including `enforced_spend_limit_reached`.
  - **Evidence:** Inspect the `429` JSON error body and `request-id` for spend-limit details.
  - **Diagnosis:** The workspace hit a hard spend cap rather than a transient `RPM`, `ITPM`, or `OTPM` burst.
  - **Fix:** Inspect the error body, and halt and page billing or operations immediately when `enforced_spend_limit_reached` appears.
  - **Exam trap:** Do not retry every `429` error blindly with exponential backoff.
- **Futile retries on `404`, `413`, or `500` carrying `x-should-retry: false`:**
  - **Cause:** The retry wrapper checks only status codes or retries every `500` without inspecting `x-should-retry`, `404` model retirement, or `413` payload limits.
  - **Evidence:** Response headers show `x-should-retry: false`, or status codes report `404 not_found_error` (such as a retired model) or `413`.
  - **Diagnosis:** The server explicitly signaled that retrying will not succeed, or the request targets an invalid model or oversized payload.
  - **Fix:** Halt immediately when `x-should-retry` equals `"false"` or on `400`/`401`/`403`/`404`/`413`/`stop_reason == "refusal"`, and honor `Retry-After` when retrying `429 rate_limit_error`, `500`, or `529`.
  - **Exam trap:** Never ignore `x-should-retry: false` on a `500 api_error` or retry `404` model retirements.
- **`400 BadRequestError` after upgrading to `claude-sonnet-5-5`:**
  - **Cause:** The request payload still sends `thinking={"type": "enabled", "budget_tokens": ...}` or a trailing assistant prefill message.
  - **Evidence:** Inspect the request JSON payload for `thinking` settings and any trailing `assistant` message.
  - **Diagnosis:** Claude `4.7+` and `5.x` reject `budget_tokens` with `400`, and `4.6+` reject assistant prefill with `400`.
  - **Fix:** Switch to `thinking={"type": "adaptive"}` paired with `output_config={"effort": ...}`, and remove any trailing assistant prefill.
  - **Exam trap:** Do not assume `budget_tokens` and assistant prefill remain valid on `5.x` models.
- **`400 BadRequestError` on Microsoft Foundry only:**
  - **Cause:** The request uses the Files API, Agent Skills, Dynamic Filtering, or Programmatic Tool Calling.
  - **Evidence:** Compare the target cloud endpoint against the beta headers and features in the request.
  - **Diagnosis:** Microsoft Foundry returns `400` on those four unsupported features.
  - **Fix:** Use inline or chunked payloads and standard tool calling to maintain Foundry parity.
  - **Exam trap:** Never assume 100% feature parity across all third-party cloud providers.
- **`400 BadRequestError` on a Vision request:**
  - **Cause:** An uploaded image exceeds `8000px` on one side, or exceeds `2000px` in a multi-image batch.
  - **Evidence:** Inspect the image pixel dimensions (`width x height`) before encoding.
  - **Diagnosis:** The image exceeded the Vision API dimension limit.
  - **Fix:** Pre-resize images client-side so the long edge is `<= 1568px`.
  - **Exam trap:** Avoid sending raw `4000px+` screenshots under the assumption that larger files improve `OCR`.
- **Prompt works in Claude Code but fails via the raw Messages API:**
  - **Cause:** The prompt relied on `.claude/rules/` or `CLAUDE.md` files that Claude Code loads automatically.
  - **Evidence:** Compare the Claude Code session context against the raw API `system` and `messages` payloads.
  - **Diagnosis:** The raw Messages API provides no automatic surface scaffolding.
  - **Fix:** Explicitly load and pass the required rules into `system` at your application boundary.
  - **Exam trap:** Do not assume `claude.ai` or Claude Code rules apply automatically to raw API calls.
- **Exposing API credentials:**
  - **Cause:** The `x-api-key` is embedded in browser JavaScript, a mobile app bundle, or a committed `.env` file.
  - **Evidence:** Inspect the client-side network bundle or Git commit history for leaked keys.
  - **Diagnosis:** A secret leaked outside the trusted server-side boundary.
  - **Fix:** Move all `/v1/messages` calls behind a server-side proxy, inject the key from a secrets manager, and rotate the exposed key immediately.
  - **Exam trap:** Never call `POST /v1/messages` directly from a browser `SPA`.
- **Incorrect token accounting:**
  - **Cause:** The billing or quota tracker sums only `usage.input_tokens`.
  - **Evidence:** The `response.usage` object shows non-zero `cache_creation_input_tokens` and `cache_read_input_tokens`.
  - **Diagnosis:** The uncached `input_tokens` field excludes cached prefix tokens.
  - **Fix:** Sum `input_tokens`, `cache_creation_input_tokens`, and `cache_read_input_tokens`, and apply write and read multipliers per `D5`.
  - **Exam trap:** Do not treat `usage.input_tokens` as the total prompt size when prompt caching is active.

To make sure you do not fall for look-alike exam distractors on those failure modes, review the side-by-side comparisons below.

---

## 8. What Candidates Commonly Confuse

| Concept A | Concept B | Difference | How to identify in a scenario | Memory aid |
|---|---|---|---|---|
| **`content_block_stop`** | **`message_stop`** | `content_block_stop` ends one block (`thinking`, `text`, or `tool_use`); `message_stop` is the terminal event for the entire response. | The stream truncates immediately after a `thinking` block or the first text block instead of returning the full response. | `content_block_stop` finishes one piece, whereas `message_stop` means the entire response is done. |
| **Transient `429` (`RPM`/`ITPM`/`OTPM`)** | **`429` `enforced_spend_limit_reached`** | Transient `429` clears after backoff; `enforced_spend_limit_reached` is a hard billing stop that never clears on retry. | Check whether the `429` JSON error body cites `enforced_spend_limit_reached` rather than `rate_limit_error`. | Retry rate-limit errors with jittered backoff, but halt and alert immediately on a spend limit. |

For additional Domain 2 look-alikes (`Batches vs. ZDR`, `First-Party Files API vs. Bedrock/Vertex/Foundry`, and `output_config={"format": ...}` vs. `output_format=`), see [Exam Distractors & Look-Alikes — Domain 2](../Cheat-Sheets/Exam-Distractors-and-Lookalikes.md#domain-2-applications--integration-20).

### 8.1 4-Step MCQ Decision Process

1. **Identify the layer:** Determine whether the issue is request mechanics (`stop_reason`, `tool_use`, Batches), application boundaries/config, or resilience (streaming, retries, Files API).
2. **Check the binding constraint:** Look for `< 5s` latency, `ZDR` compliance, `32 MB` / `100`-page cloud limits, or non-retryable error classes.
3. **Select the documented API fix:** Handle `message_stop` as terminal, distinguish transient `429`/`529` from `enforced_spend_limit_reached` or `400`, and respect `1P` vs. cloud Files API parity.
4. **Verify end-to-end loop integrity:** Confirm `tool_result` blocks match `tool_use` IDs and configuration changes are pinned across `dev`, `staging`, and `CI`.

### 8.2 Common Mistakes That Cost Marks

1. **`content_block_stop` is not the end of the stream:** Always wait for `message_stop` and inspect `message_delta` `stop_reason`.
2. **Message Batches are incompatible with `ZDR`:** Batches retain results for 29 days, so `ZDR` workloads must use the Realtime Messages API.
3. **Not every `HTTP 429` should be retried:** `enforced_spend_limit_reached` is a hard billing stop that fails on every retry.
4. **The Files API (`client.files.upload()`) is first-party only:** Bedrock, Vertex AI, and Foundry reject `file_id` references or enforce the `32 MB` / `100`-page inline limit.
5. **Every `tool_use` block requires a matching `tool_result`:** Returning partial assistant text when `stop_reason == "tool_use"` leaves the turn incomplete.
6. **Configuration changes affect `SDLC` environments differently:** Pin model IDs and test `settings.json` / `CLAUDE.md` changes in `CI` before rollout.
7. **Never slice message history blindly (`history[-N:]`):** Trimming by raw count can cut between an assistant `tool_use` and its `user` `tool_result`, triggering `HTTP 400`. Always trim on a complete turn boundary.
8. **Plugin dependency tags require `<plugin-name>--v<version>`:** Bare `v2.1.6` tags are ignored by semver dependency resolution; generate compliant tags with `claude plugin tag`.

**Quick Exam-Trap Pairs (`✗` vs. `✓`):**
- ✗ Stopping SSE parsing on `content_block_stop`. → ✓ Buffer until `message_stop` and read `stop_reason` from `message_delta`.
- ✗ Catching `RateLimitError` before `EnforcedSpendLimitReachedError`. → ✓ Catch `EnforcedSpendLimitReachedError` first and halt immediately.
- ✗ Relying on `fallbacks` (`server-side-fallback-2026-07-01`) for `529`/`429`. → ✓ `fallbacks` retries safety `refusal` only; handle capacity failover in your own code.
- ✗ Using `continue_conversation=True` in a multi-user service. → ✓ Isolate and pass `resume=session_id` per authenticated `(tenant_id, user_id, conversation_id)`.

### 8.3 Split-Pane Exam Drills (Bug-Hunt Code + Dense-Prose Option Diff)

Work through both split-pane drills below before checking the hidden walkthroughs. They mirror the two hardest Domain 2 item formats on `CCDV-F`: multi-defect asynchronous code review and near-identical dense-prose architecture options.

#### Drill A — 34-Line Multi-Bug Code Walkthrough (`AsyncAnthropic` Streaming + Tool Loop + Retry)

Inspect the 34-line Python handler below (`INVOICE_SCHEMA` and `execute_tool` are defined elsewhere). Identify **all 5 defects** and write down the exact fix for each line range before opening the answer key.

```python
async def run_invoice_turn(client: AsyncAnthropic, messages: list[dict], tools: list[dict]) -> dict:
    try:
        async with client.messages.stream(
            model="claude-sonnet-5-6",
            max_tokens=1024,
            thinking={"type": "adaptive"},
            tools=tools,
            citations={"enabled": True},
            output_config={"format": {"type": "json_schema", "schema": INVOICE_SCHEMA}},
            messages=messages,
        ) as stream:
            tool_args: dict = {}
            async for event in stream:
                if event.type == "content_block_delta" and event.delta.type == "input_json_delta":
                    tool_args = json.loads(event.delta.partial_json)
                elif event.type == "content_block_stop":
                    break
            final = await stream.get_final_message()
        if final.stop_reason == "tool_use":
            for call in [b for b in final.content if b.type == "tool_use"]:
                res = await execute_tool(call.name, tool_args)
                messages.append({"role": "user", "content": [
                    {"type": "text", "text": "Result:"},
                    {"type": "tool_result", "tool_use_id": call.id, "content": res},
                ]})
            return await run_invoice_turn(client, messages, tools)
        if final.stop_reason != "end_turn":
            raise RuntimeError(f"Stopped with {final.stop_reason}")
        return json.loads(next(b for b in final.content if b.type == "text").text)
    except APIStatusError as err:
        if err.status_code in (429, 500, 529):
            await asyncio.sleep(2.0)
            return await run_invoice_turn(client, messages, tools)
        raise
```

<details>
<summary>Reveal Bug-Hunt Answer Key (5 Defects & Exact Fixes)</summary>

1. **Lines 8–9 (`citations` combined with `output_config.format`):** Passing `citations={"enabled": True}` alongside `output_config={"format": ...}` in the same request returns **`HTTP 400`**. **Fix:** Split the workflow into a two-step **Cite-then-Extract** pipeline—run the first call with `citations={"enabled": True}` on `"type": "document"` blocks, then run a second call with `output_config={"format": ...}` (ensuring `additionalProperties: false` on every object and running `anthropic.transform_schema()` if `INVOICE_SCHEMA` includes bounds such as `minimum`). Note also that on `claude-sonnet-5-6`, `stop_reason == "schema_enforcement_failed"` returns `HTTP 200` and bills full tokens, which Line 27 catches cleanly by requiring `final.stop_reason == "end_turn"`.
2. **Lines 14–15 (Parsing partial `input_json_delta` chunks immediately):** `event.delta.partial_json` emits incomplete JSON string fragments, and parallel tool calls stream across separate block indexes. Calling `json.loads()` per delta crashes or stores truncated arguments. **Fix:** Buffer fragments in a dictionary keyed by `event.index` (`buffers[event.index].append(event.delta.partial_json)`), parse JSON once when `content_block_stop` fires for that `event.index`, or read the assembled `call.input` dictionary from `final.content`.
3. **Lines 16–17 (Breaking the stream on `content_block_stop`):** `content_block_stop` ends only a single block (for example, `thinking` at `index=0`), so breaking there truncates subsequent `text` or `tool_use` blocks and skips `message_delta` and `message_stop`. **Fix:** Remove `break` on `content_block_stop`, iterate until `message_stop`, and raise immediately if a mid-stream `event.type == "error"` arrives.
4. **Lines 19–25 (Missing `assistant` turn, split `tool_result` messages, and `text` before `tool_result`):** The loop never appends `{"role": "assistant", "content": final.content}`, creates a separate `user` message for each `tool_use` call instead of grouping parallel results, and places a `"text"` block ahead of `"tool_result"`, triggering **`HTTP 400`**. **Fix:** Append `{"role": "assistant", "content": final.content}` first, execute every `tool_use` block, and append **one** `user` message containing **all** `tool_result` blocks **before** any optional `text` block.
5. **Lines 31–33 (Blind retries ignoring `x-should-retry` and `enforced_spend_limit_reached`):** Retrying every `429`, `500`, and `529` indefinitely with a flat 2-second sleep creates retry storms on workspace spend caps (`enforced_spend_limit_reached`) and deterministic `500` errors carrying `x-should-retry: false`. **Fix:** Inspect `err.response.headers.get("x-should-retry") == "false"` and `"enforced_spend_limit_reached" in str(err).lower()` to halt and alert immediately, pass a bounded `attempt` counter, and retry transient `429 rate_limit_error`, `500` (when `x-should-retry` is not `"false"`), and `529` using exponential backoff with jitter while honoring `Retry-After`.

</details>

#### Drill B — Dense-Prose Option-Diff Elimination (Cross-Cloud, `file_id`, `ZDR`, and Streaming)

**Scenario (Left Pane):** Meridian Legal Cloud operates a real-time contract-review assistant (`< 4.0`-second time-to-first-token via Server-Sent Events (`SSE`) streaming with `thinking={"type": "adaptive"}`) under a strict **Zero Data Retention (`ZDR`)** client mandate. Its primary workspace runs on **Microsoft Foundry** with a secondary failover workspace on the **First-Party (`1P`) Anthropic API** (replacing an earlier **Amazon Bedrock** prototype). Multi-tenant analysts upload `42 MB` litigation PDFs and `8 MB` `.csv` billing ledgers from a browser Single-Page Application (`SPA`) and ask interactive follow-up questions about exact ledger totals and contract clauses. Which architecture satisfies **all** platform, security, latency, and `ZDR` constraints?

- **A.** Upload every `42 MB` litigation PDF and `.csv` ledger once via the `GA` Files API (`client.files.upload()`) and pass the returned `file_id` directly inside `"type": "document"` blocks across both Microsoft Foundry and the `1P` failover, storing the `file_id` inside the browser `SPA` session state for rapid follow-ups. Stream adaptive thinking responses over `SSE` using `AsyncAnthropic` until `message_stop` arrives while reading `stop_reason` from `message_delta` to meet the `< 4.0`-second latency target under `ZDR`. For multi-tenant `.csv` arithmetic queries, keep `"type": "document"` active on both clouds so the model computes ledger totals uniformly without cloud-specific preprocessing.
- **B.** Split `42 MB` PDFs into compliant inline segments (`<= 32 MB`) and pre-extract or pre-compute `.csv` ledger tables before sending requests to Microsoft Foundry, while reserving the `GA` Files API (`client.files.upload()`, with `file_id` mapped server-side from opaque tenant document Universally Unique Identifiers (`UUIDs`), plus `container_upload` with code execution for `.csv`) strictly for the `1P` Anthropic API failover. Route all interactive `ZDR` queries over the Realtime Messages API with `AsyncAnthropic` streaming (`thinking={"type": "adaptive"}`), accumulating every content block after `thinking` (`index=0`) until `message_stop` rather than breaking on `content_block_stop`. Avoid Message Batches (`24`-hour window and `29`-day output retention) and avoid Programmatic Tool Calling, Agent Skills, and Dynamic Filtering on Foundry so every request satisfies `ZDR`, `< 4.0`-second streaming latency, and cross-cloud parity.
- **C.** Keep the `42 MB` PDFs unsplit as single inline `"type": "document"` payloads on both Microsoft Foundry and the Amazon Bedrock backup to avoid chunking complexity, and disable the `GA` Files API (`client.files.upload()`) on `1P` as well so both environments share identical payload logic. Stream adaptive thinking over `SSE` and close the user interface stream as soon as the first `content_block_stop` arrives so the `< 4.0`-second latency ceiling is never breached by trailing text blocks. Offload multi-document follow-up analytics to the Message Batches API with `cache_control={"type": "ephemeral"}` because batch outputs automatically inherit `ZDR` protection when `thinking` is enabled.
- **D.** Enable the `GA` Files API (`client.files.upload()`), Programmatic Tool Calling, and Dynamic Filtering on Microsoft Foundry alongside `thinking={"type": "adaptive"}` so Foundry handles `42 MB` PDFs and `.csv` ledgers natively without splitting or server-side `file_id` mapping. Maintain strict `ZDR` and `< 4.0`-second interactive latency by running `client.messages.stream()` until `message_stop` while forwarding client-supplied `file_id` tokens directly from the `SPA` for workspace caching. When `HTTP 400` occurs during peak Foundry traffic, wrap the call in exponential backoff retries (`max_attempts=5`) alongside `x-should-retry` overrides until the file payload clears.

<details>
<summary>Reveal Mechanism-Diff Walkthrough & Option Rationales</summary>

| Option | Operative Mechanism & Platform | Violated Binding Constraint |
|---|---|---|
| **A** | Uses the `GA` Files API (`client.files.upload()`) on Microsoft Foundry, puts `.csv` in `"type": "document"`, and stores `file_id` in browser `SPA` state. | Triggers **`HTTP 400`** on Foundry (Files API unsupported) and `.csv` in `document`, plus creates an **`IDOR`** vulnerability from client-held `file_id`. |
| **B** | Splits PDFs for Foundry (`<= 32 MB`), keeps the `GA` Files API (`client.files.upload()`), server-side `UUID` mapping, and `container_upload` for `.csv` on `1P` only, streams via `AsyncAnthropic` until `message_stop`, and stays off Batches. | **None — satisfies all constraints** (`ZDR`, `< 4.0s` `SSE` latency, Foundry parity, `IDOR` prevention, and exact `.csv` execution). |
| **C** | Sends unsplit `42 MB` PDFs on Bedrock/Foundry, breaks stream on first `content_block_stop`, and routes follow-ups to Message Batches. | Exceeds Bedrock's **`32 MB`** inline cap, truncates responses after `thinking` (`index=0`), and violates **`ZDR`** and **`< 4.0s`** latency (`29`-day Batch retention). |
| **D** | Enables unsupported beta tools and Files API on Foundry, accepts client `file_id`, and retries `HTTP 400` five times. | Fails on Foundry with **`HTTP 400`** (Files API, Programmatic Tool Calling, Dynamic Filtering), exposes **`IDOR`**, and retries non-retryable **`400`** errors. |

- **Correct Answer:** **`B`**
- **Domain & Main Topic:** `D2` — Applications and Integration / `D2.1`, `D2.2`, `D2.4`: Multi-Cloud Parity, Files API (`IDOR` and `.csv`), `SSE` Lifecycle, and `ZDR`
- **Why Correct:** Option **B** respects every cloud boundary and security rule simultaneously: Microsoft Foundry rejects the Files API (`client.files.upload()`), Programmatic Tool Calling, Agent Skills, and Dynamic Filtering (`HTTP 400`), so PDFs are chunked to compliant inline sizes (`<= 32 MB`) and `.csv` totals are pre-computed on Foundry, whereas the `1P` failover uses the `GA` Files API (`client.files.upload()`) with server-side `UUID`-to-`file_id` mapping (preventing `IDOR`) and `container_upload` for `.csv`. Meanwhile, `AsyncAnthropic` streams `thinking={"type": "adaptive"}` until `message_stop` on the Realtime Messages API, preserving `< 4.0`-second latency and strict `ZDR`.
- **Why Other Options Are Incorrect:**
  - **A:** Calling the Files API (`client.files.upload()`) on Microsoft Foundry returns `HTTP 400`, sending `.csv` files in `"type": "document"` blocks fails with `HTTP 400` or forces approximate math, and exposing raw `file_id` values in the browser `SPA` allows cross-tenant `IDOR` access.
  - **C:** Inline `42 MB` PDFs exceed Amazon Bedrock's `32 MB` ceiling, breaking on the first `content_block_stop` cuts off visible text right after the `thinking` block, and the Message Batches API is both too slow (`24`-hour window) and excluded from `ZDR` (`29`-day retention).
  - **D:** Microsoft Foundry returns `HTTP 400` on the Files API, Programmatic Tool Calling, and Dynamic Filtering, forwarding client-supplied `file_id` tokens creates an `IDOR` exposure, and retrying `HTTP 400` causes futile retry storms because `400` is a permanent client error.
- **When to Pick Which (Exam Hint):** Eliminate cross-cloud prose options fast by scanning four checkpoints: (1) **the Files API (`client.files.upload()`), Programmatic Tool Calling, Dynamic Filtering, and Agent Skills are `1P`-only (`HTTP 400` on Foundry, and a `32 MB` cap on Bedrock and Vertex AI)**, (2) **`.csv` belongs in `container_upload` on `1P` (never `document`)**, (3) **`file_id` must be mapped server-side (`IDOR` guard)**, and (4) **`ZDR` paired with `< 4s` latency disqualifies Message Batches**, while **`content_block_stop` never closes an `SSE` stream**.

</details>

Now test your recall on these mechanics and edge cases before checking the answer key.

---

## 9. Active Recall, Flashcards & Teach-Back Prompts

🧠 **Active Recall Check:** Answer these **before** checking the answer key below.

1. **Flashcard 1:** In a streaming Messages API response, which `SSE` event carries `stop_reason`, and which `SSE` event signals the end of the stream?
2. **Flashcard 2:** What is the maximum long-edge pixel size you should resize images to client-side for Vision calls, and what dimension triggers an immediate `400` rejection?
3. **Scenario Prompt:** Your team runs a nightly classification job on 60,000 customer support transcripts. Latency can be up to 12 hours, and cost is the top priority. Last week, Legal added a strict Zero Data Retention (`ZDR`) requirement. Can you still use the Message Batches API?
4. **Teach-Back Prompt:** Explain in 2–3 plain sentences why a prompt that works reliably in Claude Code can suddenly ignore repository formatting rules when moved to a Python microservice calling `client.messages.create()`.
5. **Debug Prompt:** After migrating from `claude-sonnet-4-5-20250929` to `claude-sonnet-5-5`, your microservice starts throwing `400 BadRequestError` on every request. Name two deprecated request parameters that cause `400` on `5.x`.

### Active Recall Answer Key

1. **Answer 1:** `message_delta` carries `stop_reason` (such as `"end_turn"`, `"tool_use"`, or `"max_tokens"`), and `message_stop` is the terminal event.
2. **Answer 2:** Pre-resize images to **`<= 1568px`** on the long edge (avoiding wasted upload bandwidth from automatic downscaling). Any dimension exceeding **`8000px`** (or `> 2000px` in multi-image batches) triggers HTTP `400`.
3. **Answer 3:** **No, you cannot use the Message Batches API.** The Message Batches API retains results for **29 days** and is **excluded from `ZDR`**, so you must use the Realtime Messages API under a `ZDR` agreement.
4. **Answer 4:** Claude Code automatically loads `CLAUDE.md` and `.claude/rules/` into its harness context. The raw Messages API has no surface scaffolding, so your Python application must explicitly load and pass those rules in `system` or `messages` at the application boundary.
5. **Answer 5:** Two deprecated parameters trigger `HTTP 400` on `5.x` models. First, `thinking={"type": "enabled", "budget_tokens": ...}` is rejected on `4.7+` and `5.x`, so you must switch to `thinking={"type": "adaptive"}` paired with `output_config={"effort": ...}`. Second, trailing `assistant` prefill messages are rejected on `4.6+` and `5.x` models.

Use the mastery checklist below to verify your readiness across every Domain 2 skill and jump directly to any section that needs reinforcement.

---

## 10. Mastery Checklist & Remediation

- [ ] ✅ **SSE & `stop_reason`:** I wait for `message_stop`, read `stop_reason` from `message_delta`, and handle `tool_use`, `max_tokens`, `refusal`, and mid-stream `error` events. *(If missed, review [Section 3](#3-core-mental-model-stateless-request-response-state-machine--streaming) and [Section 4.1](#41-messages-api-mechanics).)*
- [ ] ✅ **API Compatibility:** I use `thinking={"type": "adaptive"}` paired with `output_config={"effort": ...}` on `4.7+` and `5.x` models, avoid assistant prefill on `4.6+`, and never combine `output_config.format` with Citations. *(If missed, review [Section 4.1](#41-messages-api-mechanics) and [Section 5](#5-progressive-worked-examples-python-312).)*
- [ ] ✅ **Vision & Batches:** I pre-resize Vision inputs to `<= 1568px` (`8000px` hard limit) and know Batch limits (`100K` req / `256 MB`, `24h`, `50%` off, `29d` retention, no `ZDR`). *(If missed, review [Section 4.1](#41-messages-api-mechanics).)*
- [ ] ✅ **Resilience & Cloud Parity:** I never retry `400`, `401`/`403`, or `enforced_spend_limit_reached` `429` errors, and I account for Bedrock/Vertex `32 MB` caps and Foundry `400` exclusions. *(If missed, review [Section 4.4](#44-integration-resilience-files-api--cloud-parity) and [Section 7](#7-failure-modes--troubleshooting).)*
- [ ] ✅ **SDLC & Surfaces:** I pin model snapshots, track retirements (`claude-sonnet-4-5-20250929` retired `2026-11-30`), and manage surface vs. raw API boundaries explicitly. *(If missed, review [Section 4.2](#42-application-boundary-and-surface-behavior-first-party-api-vs-managed-surfaces) and [Section 4.3](#43-configuration-and-sdlc-integration-versioning-prompts-schemas-and-model-pins).)*

> **Diagnostics, Reliable Approach & Exam Perspective:**
> - **Diagnostics:** Work through [`AD03`](../Artifact-Diagnostics/Diagnostics.md), [`AD04`](../Artifact-Diagnostics/Diagnostics.md), [`AD05`](../Artifact-Diagnostics/Diagnostics.md), [`AD11`](../Artifact-Diagnostics/Diagnostics.md), [`AD16`](../Artifact-Diagnostics/Diagnostics.md), [`AD19`](../Artifact-Diagnostics/Diagnostics.md), [`AD21`](../Artifact-Diagnostics/Diagnostics.md), and [`AD22`](../Artifact-Diagnostics/Diagnostics.md) covering SSE `message_stop`, `input_json_delta`, `pause_turn`, `429` spend caps, Batch `custom_id`, and `file_id` `IDOR`.
> - **Reliable Approach:** Wait for `message_stop`, inspect `stop_reason` before parsing JSON (`schema_enforcement_failed`, `max_tokens`, `refusal`), retry only transient errors (`x-should-retry != "false"`), and trim message history strictly on turn boundaries.
> - **Exam Perspective:** Review Streaming vs. Batch trade-offs in [Comparison-Matrices.md](../Cheat-Sheets/Comparison-Matrices.md), drill [Progressive-Exercises.md](../Scenario-Bank/Progressive-Exercises.md), and practice verbose split-pane scenarios in [Mock-Exam-14](../Mock-Exams/Mock-Exam-14-Verbose-Reading-Pressure-Hard.md).

All technical claims, SDK defaults, and retirement dates in this guide trace back to the verified Tier-1 sources listed below.

---

## 11. Sources & Version Notes

*Verified against `RESEARCH/SOURCE-LEDGER.md` and `Exam-Blueprint.md` (`CCDV-F v1.1`) on `2026-12-01`.*

- [CCDV-F Exam Blueprint](../Exam-Blueprint.md) — Domain 2 (`20%`, ~12 scored items) covering `Messages API Mechanics`, `Application Boundary and Surface Behavior`, `Configuration and SDLC Integration`, and `Integration Resilience`.
- [PyPI `anthropic` 2.14.0](https://pypi.org/project/anthropic/2.14.0/) — Documents `anthropic>=2.14.0` defaults (`max_retries=2`, `timeout=600.0`), `.parse(output_format=...)`, and `.stream()`.
- [Streaming Messages](https://platform.claude.com/docs/en/build-with-claude/streaming) — Covers the `SSE` lifecycle from `message_start` to `message_stop`, `stop_reason` in `message_delta`, and mid-stream `error` events.
- [Vision & PDF Support](https://platform.claude.com/docs/en/build-with-claude/pdf-support) — Explains `28 x 28` patch tokenization (`ceil(w/28) * ceil(h/28)`), `1568px` auto-downscaling, `8000px` hard limits, and the `GA` Files API (`client.files.upload()`, `file_id` semantics).
- [Rate Limits](https://platform.claude.com/docs/en/api/rate-limits) — Details `RPM`, `ITPM`, `OTPM`, `enforced_spend_limit_reached`, and retry semantics.
- [Batch Processing](https://platform.claude.com/docs/en/build-with-claude/batch-processing) — Covers the Message Batches API (`100K` requests or `256 MB`, `24h` window, `50%` discount, `29d` retention, no `ZDR`).
- [Claude on Amazon Bedrock](https://platform.claude.com/docs/en/build-with-claude/claude-on-amazon-bedrock) & [Model Deprecations](https://platform.claude.com/docs/en/about-claude/models/model-deprecations) — Cover cloud parity differences (`500 MB` Files API vs. `32 MB` Bedrock/Vertex caps and Foundry `400` exclusions) and deprecations (`claude-sonnet-4-5-20250929` retired `2026-11-30`).
- **Domain courses:** *Claude Platform 101* ([Skilljar](https://anthropic-partners.skilljar.com/claude-platform-101)), *Building with the Claude API* ([Claude Academy](https://academy.claude.com/courses/building-with-the-claude-api) · [Skilljar](https://anthropic-partners.skilljar.com/claude-with-the-anthropic-api)), *The AI-native SDLC playbook* ([Skilljar](https://anthropic-partners.skilljar.com/the-ai-native-sdlc-playbook)), *Claude with Amazon Bedrock* ([Claude Academy](https://academy.claude.com/courses/claude-with-amazon-bedrock) · [Skilljar](https://anthropic-partners.skilljar.com/claude-in-amazon-bedrock)), *Claude on Google Cloud* ([Claude Academy](https://academy.claude.com/courses/claude-with-google-cloud-s-vertex-ai) · [Skilljar](https://anthropic-partners.skilljar.com/claude-with-google-vertex)), and partner-gated `CCDV-F` prep on [Anthropic Partner Academy](https://anthropic-partners.skilljar.com/).
- **Best practices:** Resize images client-side to `<= 1568px` on the long edge, check `stop_reason` before parsing structured JSON, and gate `SDLC` prompt and schema changes in `CI/CD` ([GitHub Source Repository](https://github.com/dip4k/claude_cert_developer_foundation_prep)).
