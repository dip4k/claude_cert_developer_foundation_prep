# 🌊 Deep-Dive Scenario: SSE Streaming, Error Semantics & Context Compaction (`CCDV-F v1.1`)

> 🔗 **Cross-Domain Synthesis:** Unifies `S05` (`D2.1`) and `S17` (`D6.1`) in [`Scenarios.md`](./Scenarios.md) with `D2.4` (Integration Resilience) into one end-to-end streaming, recovery, and context-management playbook.

---

## 1. The Big Picture (In Plain English)

Long-running agents and streaming web applications rarely fail with syntax errors—they fail subtly in production:
- **🫥 Blank UI:** Rendering stops early when Claude emits a `thinking` block before a `text` block in the user interface (`UI`).
- **🔁 Retry storm:** Loops hammer an account that already hit its hard billing cap.
- **⛔ Compaction conflict:** Combining two incompatible context-compaction betas returns Hypertext Transfer Protocol (`HTTP`) `400`.

`CCDV-F v1.1` tests the exact **Server-Sent Events (`SSE`) lifecycle**, **error-retry boundaries**, and **context-compaction rules**.

**Everyday Analogy — A Multi-Course Meal vs. Leaving After the Appetizer:**
Treating `content_block_stop` as the end of a streamed response is like walking out of a restaurant as soon as the waiter clears your appetizer plate (`index=0`, `thinking`) before your main course (`index=1`, `text`) ever leaves the kitchen. In a multi-course meal, you stay seated until the check arrives (`message_stop`).

- **Domains Tested (`CCDV-F v1.1`):**
  - **Domain 2 (`20%`):** `D2.1` (`SSE` event lifecycle, `stop_reason`, and `tool_use` continuation), `D2.4` (Retryable vs. non-retryable errors and mid-stream `event: error`)
  - **Domain 6 (`15%`):** `D6.1` (`compact-2026-01-12` vs. `clear_tool_uses_20250919` conflict, `compact-2026-09-04`, Case Facts pinning, and `/clear`)

### Top 3 `CCDV-F v1.1` Mistakes to Watch Out For
1. **Breaking the `SSE` loop on `content_block_stop`:** When `thinking={"type": "adaptive"}` is enabled, block `0` is a `thinking` block and block `1` is the `text` block. Exiting on the first `content_block_stop` drops the entire answer with zero logged exceptions.
2. **Retrying HTTP `429` blindly when `error.type == "enforced_spend_limit_reached"`:** Standard `429 rate_limit_error` responses are transient and should be retried with exponential backoff and jitter, whereas `enforced_spend_limit_reached` is a hard billing cap that will never succeed on retry.
3. **Combining `compact-2026-01-12` and `clear_tool_uses_20250919` in one call:** Threshold compaction (`compact-2026-01-12`) and context editing (`context-management-2025-06-27`) are Application Programming Interface (`API`)-incompatible in the same request and always return `HTTP 400`.

---

## 2. Core Terminology & Study-Guide Anchor

For full wire-format event tables, error-code matrices, and compaction parameter references, see [D2 Study Guide](../Domain-Study-Guides/D2-Applications-and-Integration.md), [D6 Study Guide](../Domain-Study-Guides/D6-Prompt-and-Context-Engineering.md), and [Quick-Reference.md](../Cheat-Sheets/Quick-Reference.md). In this scenario, focus on four terms:
- **`content_block_stop` vs. `message_stop`:** `content_block_stop` closes only a single indexed block (`thinking`, `text`, or `tool_use`), whereas `message_stop` is the only signal that the full turn is complete.
- **`input_json_delta`:** Partial JavaScript Object Notation (`JSON`) string fragments for a `tool_use` block that must be buffered per `event.index` and parsed only when that block's `content_block_stop` fires.
- **`enforced_spend_limit_reached`:** A non-retryable `HTTP 429` sub-type indicating a hard workspace billing cap, unlike transient `rate_limit_error`.
- **Context rot and compaction compatibility:** Model accuracy degrades as stale tool outputs bloat conversation history. You should prune old tool payloads with `clear_tool_uses_20250919`, optionally pair it with `compact-2026-09-04`, and never combine it with `compact-2026-01-12`.

---

## 3. How the System Works (End-to-End Lifecycle)

The diagram below traces a single streaming request from the moment the `SSE` stream opens until your application commits a complete response, executes requested tools, or retries a transient failure.

```mermaid
---
config:
  fontFamily: "Arial, sans-serif"
  flowchart:
    padding: 16
---
flowchart TD
    Stream["SSE Stream Starts\n(HTTP 200 OK)"] --> Ev{"Incoming\nSSE Event?"}
    Ev -->|"content_block_delta"| Accum["Buffer by Block Index\n(thinking / text / json)"]
    Accum --> Ev
    Ev -->|"content_block_stop"| ParseBlock["Finalize Block\n(Parse tool JSON if\ntool_use); Keep Reading"]
    ParseBlock --> Ev
    Ev -->|"message_delta"| Reason["Capture stop_reason\n& output_tokens"]
    Reason --> Ev
    Ev -->|"error (e.g. 529)"| Discard["Discard Partial Output\nLog request-id + Retry"]
    Ev -->|"message_stop"| Commit["Commit Complete Turn\nCheck stop_reason"]
```

### Step-by-Step Walkthrough of a Multi-Block Stream
1. **Connection opens (`message_start`):** Wait for the API to return `HTTP 200 OK` and emit `message_start`, then initialize your per-request buffers and record the message ID and initial `input_tokens` count. Initializing fresh buffers on every attempt guarantees that a retried stream starts from a clean slate instead of mixing tokens from a failed attempt. A common exam trap is assuming that receiving `HTTP 200 OK` means the entire response succeeded, when in reality a server error can still arrive later inside the stream as an `event: error`.
2. **Block `0` streams (`thinking`):** When adaptive thinking is enabled, Claude first emits `content_block_start` at index `0`, streams one or more `thinking_delta` events, and closes that block with `content_block_stop` at index `0`. Your event loop must recognize that this stop event closes only the reasoning block and must keep reading the stream for subsequent blocks. If you break out of the loop on the first `content_block_stop`, your application silently drops the entire user-facing answer with zero logged exceptions.
3. **Subsequent blocks stream (`text` or `tool_use`):** After the reasoning block finishes, Claude opens index `1` (and additional indices such as index `2` for parallel tool calls), streams `text_delta` or `input_json_delta` fragments, and closes each block with its own `content_block_stop`. Storing fragments in separate buffers keyed by `event.index` keeps interleaved or sequential blocks cleanly separated until each block is complete. Calling `json.loads()` on an individual `input_json_delta` chunk or concatenating fragments across different indices will fail with a JSON decode error and break tool execution.
4. **Stop metadata arrives (`message_delta`):** After every content block closes, the server sends `message_delta` carrying the authoritative `stop_reason` (such as `"end_turn"`, `"tool_use"`, or `"max_tokens"`) along with the final `output_tokens` count. Always read `stop_reason` from this event so your application knows whether to finish the turn, run requested tools and send back `tool_result` blocks, or handle a truncated reply. Guessing the turn outcome from the last text chunk instead of `message_delta` causes agents to skip tool calls or hide token-limit truncations.
5. **Stream terminates (`message_stop`):** Treat `message_stop` as the sole confirmation that the full turn finished cleanly before you commit the output or return it to downstream callers. This strict boundary prevents half-written answers or malformed tool inputs from entering your conversation history when a network drop or mid-stream `event: error` cuts the connection short. If the stream closes before `message_stop` arrives or emits `event: error`, discard all partial buffers from that attempt, log the request ID, and retry cleanly with backoff and jitter.

---

## 4. Resilient Multi-Block Streaming Pattern (`D2.1` & `D2.4`)

The Python 3.12+ function below combines multi-block `SSE` parsing (`thinking`, `text`, and `tool_use` JSON buffering) with domain-accurate retry classification. For the raw `SSE` wire format, `tool_result` continuation, and full status-code reference, see [D2 Study Guide](../Domain-Study-Guides/D2-Applications-and-Integration.md).

```python
import json, random, time
from typing import Any
from anthropic import Anthropic, APIStatusError, APITimeoutError, RateLimitError


def stream_turn_with_resilience(
    client: Anthropic, messages: list[dict[str, Any]], tools: list[dict[str, Any]], max_attempts: int = 4
) -> tuple[str, str | None, list[dict[str, Any]], Any]:
    """Stream one multi-block turn with safe JSON buffering and retry classification."""
    for attempt in range(1, max_attempts + 1):
        text_chunks, json_bufs, tool_meta, parsed_tools = [], {}, {}, []
        stop_reason, saw_stop = None, False
        try:
            with client.messages.stream(
                model="claude-haiku-5-5", max_tokens=2048,
                thinking={"type": "adaptive"}, tools=tools, messages=messages,
            ) as stream:
                for ev in stream:
                    if ev.type == "content_block_start" and ev.content_block.type == "tool_use":
                        tool_meta[ev.index] = {"id": ev.content_block.id, "name": ev.content_block.name}
                        json_bufs[ev.index] = []
                    elif ev.type == "content_block_delta":
                        if ev.delta.type == "text_delta":
                            text_chunks.append(ev.delta.text)
                        elif ev.delta.type == "input_json_delta":
                            json_bufs[ev.index].append(ev.delta.partial_json)
                    elif ev.type == "content_block_stop" and ev.index in tool_meta:
                        meta = tool_meta[ev.index]
                        parsed_tools.append({**meta, "input": json.loads("".join(json_bufs[ev.index]) or "{}")})
                    elif ev.type == "message_delta":
                        stop_reason = getattr(ev.delta, "stop_reason", None)
                    elif ev.type == "error":
                        raise RuntimeError(f"Mid-stream SSE error: {ev.error.type}")
                    elif ev.type == "message_stop":
                        saw_stop = True
                if not saw_stop:
                    raise RuntimeError("Stream truncated before message_stop.")
                return "".join(text_chunks), stop_reason, parsed_tools, stream.get_final_message()
        except RateLimitError as exc:
            headers = {k.lower(): v for k, v in getattr(getattr(exc, "response", None), "headers", {}).items()}
            if headers.get("x-should-retry", "").lower() == "false" or "enforced_spend_limit_reached" in str(exc).lower() or attempt == max_attempts:
                raise
            retry_after = float(headers["retry-after"]) if headers.get("retry-after", "").replace(".", "", 1).isdigit() else None
        except APIStatusError as exc:
            headers = {k.lower(): v for k, v in getattr(getattr(exc, "response", None), "headers", {}).items()}
            if headers.get("x-should-retry", "").lower() == "false" or exc.status_code not in (500, 502, 503, 529) or attempt == max_attempts:
                raise
            retry_after = float(headers["retry-after"]) if headers.get("retry-after", "").replace(".", "", 1).isdigit() else None
        except (APITimeoutError, RuntimeError):
            if attempt == max_attempts:
                raise
            retry_after = None
        delay = retry_after if retry_after is not None else min(16.0, (2 ** (attempt - 1)) + random.uniform(0.0, 0.5))
        time.sleep(delay)
    raise RuntimeError("Exhausted retry attempts.")
```

When `stop_reason == "tool_use"`, append `{"role": "assistant", "content": final_message.content}` **unchanged** (preserving `ThinkingBlock` cryptographic signatures) followed by a `user` turn containing one `tool_result` block per `tool_use.id`.

#### Step-by-step code walkthrough
- **Reset buffers inside the retry loop (`text_chunks, json_bufs, tool_meta, parsed_tools` and `saw_stop = False`):** Every retry starts with empty containers so a transient mid-stream failure never leaks stale text or half-finished JSON into the next attempt.
- **Track `tool_use` metadata and JSON chunks by `ev.index`:** Creating a dedicated buffer for each `content_block_start` prevents parallel tool calls from colliding, and parsing `"".join(json_bufs[ev.index])` only on `content_block_stop` eliminates premature `JSONDecodeError` crashes on partial `input_json_delta` fragments.
- **Do not break on `content_block_stop`:** Notice that the `elif ev.type == "content_block_stop"` branch finalizes a single tool block and lets the `for ev in stream:` loop continue. This prevents the classic blank-UI bug where adaptive thinking closes block `0` before the `text` block at index `1` begins.
- **Treat `ev.type == "error"` and a missing `message_stop` as failures:** Raising `RuntimeError` immediately discards partial buffers and sends the attempt into retry handling, preventing corrupted or truncated answers from being committed as complete turns.
- **Respect `x-should-retry`, `enforced_spend_limit_reached`, and HTTP status codes:** In the `RateLimitError` handler, checking `x-should-retry == "false"` and `"enforced_spend_limit_reached"` ensures the worker fails fast on hard billing caps instead of causing a retry storm. In `APIStatusError`, retrying only `500`, `502`, `503`, and `529` avoids wasting retries on permanent `400`-level client bugs.
- **Honor `retry-after` or apply exponential backoff with jitter:** Using the server's `retry-after` header when present, or falling back to capped exponential backoff (`min(16.0, ...)`) plus `random.uniform(0.0, 0.5)` jitter, spreads out concurrent retries so clients do not trigger a thundering-herd overload.

---

## 5. Long-Session Context Pruning & Compaction (`D6.1`)

When multi-turn tool runs bloat history past `40K`–`120K` tokens, combine four defenses instead of letting context rot degrade accuracy:
1. **Shape tool outputs and isolate noisy runs:** Return concise failure summaries from your tools rather than dumping raw multi-megabyte logs into the main conversation, and delegate broad test suites to subagents. Keeping noisy intermediate output out of the parent context prevents unnecessary token bloat and leaves more room for reasoning. An exam trap is letting every tool return raw full transcripts and expecting compaction alone to preserve accuracy.
2. **Prune stale tool results safely:** Pass `betas=["context-management-2025-06-27", "compact-2026-09-04"]` with `clear_tool_uses_20250919` so older, already-processed tool outputs are cleared once input tokens cross your trigger threshold. Never pair `clear_tool_uses_20250919` with `compact-2026-01-12` in the same request, because those two beta features are API-incompatible and always return `HTTP 400`.
3. **Pin exact Case Facts:** Place critical identifiers, dollar amounts, and hard constraints inside a `<case_facts>` block in the `system` prompt so compaction never summarizes or rounds exact values such as changing `$149.99` to roughly `$150`. Keeping authoritative facts outside the pruned message history prevents subtle numeric drift during long debugging sessions.
4. **Use `/clear` on task switches:** Start a brand-new session with `/clear` instead of compacting when you switch to an unrelated repository or task. Compacting carries over stale assumptions from the old job, which can confuse the model and waste input tokens on irrelevant history.

```python
response = client.beta.messages.create(
    model="claude-haiku-5-5",
    max_tokens=1024,
    system=[{"type": "text", "text": f"Senior debugger.\n<case_facts>\n{case_facts}\n</case_facts>"}],
    betas=["context-management-2025-06-27", "compact-2026-09-04"],
    context_management={"edits": [{"type": "clear_tool_uses_20250919", "trigger": {"type": "input_tokens", "value": 40_000}}]},
    messages=messages,
)
```

#### Step-by-step code walkthrough
- **Use `client.beta.messages.create` with explicit `betas`:** Beta context-management features require the `beta` namespace and exact beta strings. Pairing `"context-management-2025-06-27"` with `"compact-2026-09-04"` enables compatible pruning and compaction, avoiding the `HTTP 400` conflict triggered by `"compact-2026-01-12"`.
- **Keep `<case_facts>` inside `system`:** Placing exact IDs and amounts in the `system` prompt shields them from `context_management` edits on `messages`, preventing compaction from rounding or dropping required values.
- **Set `trigger` to `{"type": "input_tokens", "value": 40_000}`:** Pruning activates automatically only after input tokens reach `40_000`, so short turns keep full tool outputs intact while long runs shed stale payloads before context rot sets in.

---

## 6. Cross-Domain Practice Questions

> 💡 For `S05` (blank UI with adaptive thinking) and `S17` (`compact-2026-01-12` paired with `clear_tool_uses_20250919` returning `HTTP 400`), practice directly in [`Scenarios.md`](./Scenarios.md). Below are two cross-domain synthesis questions.

### Q1. Retry Storm on `429` vs. Mid-Stream `529`
A production worker retries every `RateLimitError` (`429`) up to 5 times, and parses whatever JSON arrived before an `event: error` (`529 overloaded_error`) so the user still gets a partial result. During a billing incident, logs show thousands of failed retries. What two fixes are required?

- **A)** Retry `400` errors as well, and pad truncated JSON with `"}"` before parsing.
- **B)** Fail fast without retrying when `429` contains `enforced_spend_limit_reached`, and discard partial output on mid-stream `event: error` (`529`) before retrying with exponential backoff and jitter.
- **C)** Disable streaming so `529` errors never occur.
- **D)** Ignore `event: error` and wait for `message_stop` anyway.

<details>
<summary>Show Answer & Explanation</summary>

- **Domain & Main Topic:** `D2.4` (Integration Resilience & Error Classification)
- **Why Correct (`B`):** An `HTTP 429` error carrying `enforced_spend_limit_reached` signals a hard workspace billing cap that cannot succeed on retry, so the worker must fail fast and alert billing instead of amplifying traffic. In addition, a mid-stream `event: error` with status `529` leaves the response incomplete and omits `message_stop`, so you must discard all partial output before retrying cleanly with exponential backoff and jitter.
- **Why Other Options Are Incorrect:**
  - **A is wrong:** This option looks tempting if you want to maximize automatic recovery, but `HTTP 400` errors represent permanent client-side bugs that will fail on every retry, and padding truncated JSON with `"}"` silently invents corrupted data that can break downstream tools.
  - **C is wrong:** Switching to non-streaming calls sounds like a simple way to avoid mid-stream errors, but non-streaming requests are still subject to transient `HTTP 529` overload responses and you lose progressive token delivery to users.
  - **D is wrong:** Waiting for `message_stop` feels safe if you assume every stream eventually finishes, but once the server emits a mid-stream `event: error` it terminates the stream without ever sending `message_stop`, leaving the worker hanging or committing incomplete data.
- **When to Pick Which (Exam Hint):** Whenever a question mentions `HTTP 429`, check the error type before choosing a retry policy: fail fast on `enforced_spend_limit_reached` and retry transient `rate_limit_error` responses with backoff and jitter. Whenever a question mentions a mid-stream `event: error`, choose the answer that discards partial buffers and retries the request rather than parsing truncated output.

</details>

---

### Q2. Streaming `tool_use` Arguments & Long-Session History Preservation
An agent streams `tool_use` calls with `thinking={"type": "adaptive"}` and `clear_tool_uses_20250919`. An engineer calls `json.loads(event.delta.partial_json)` inside `content_block_delta` and strips `ThinkingBlock` items before appending the assistant turn to `messages` to save tokens. Both tool parsing and the next API turn fail. What fixes both bugs?

- **A)** Buffer `input_json_delta` per `event.index` and parse on `content_block_stop`, and append `final_message.content` unchanged so `ThinkingBlock` signatures stay intact while `clear_tool_uses_20250919` prunes old tool payloads.
- **B)** Call `json.loads()` on `message_start` and add `compact-2026-01-12` to the `betas` list.
- **C)** Set `tool_choice={"type": "any"}` alongside `thinking={"type": "adaptive"}` so JSON arrives in one chunk.
- **D)** Skip `tool_result` blocks when `stop_reason == "tool_use"`.

<details>
<summary>Show Answer & Explanation</summary>

- **Domain & Main Topic:** `D2.1` (`SSE` Tool-Use Streaming) & `D6.1` (Context Management)
- **Why Correct (`A`):** Because `input_json_delta` events deliver incomplete JSON fragments across multiple chunks, you must buffer those strings per `event.index` and parse them only when that block's `content_block_stop` fires. At the same time, appending `final_message.content` unchanged preserves the cryptographic signatures inside `ThinkingBlock` items so the next API turn passes validation, while `clear_tool_uses_20250919` safely trims older tool payloads to control token growth.
- **Why Other Options Are Incorrect:**
  - **B is wrong:** This option sounds plausible if you want earlier parsing and extra compaction, but `message_start` contains only message metadata with no tool arguments, and adding `compact-2026-01-12` alongside `clear_tool_uses_20250919` always triggers an `HTTP 400` incompatibility error.
  - **C is wrong:** Forcing tool execution with `tool_choice={"type": "any"}` seems like a shortcut to get cleaner output, but it is rejected with `HTTP 400` when `thinking={"type": "adaptive"}` is enabled, and it does not make streamed arguments arrive in a single JSON chunk.
  - **D is wrong:** Dropping `tool_result` blocks might look like an easy way to save tokens, but the Messages API requires every `tool_use.id` in an assistant turn to be matched by a corresponding `tool_result` block in the following `user` turn.
- **When to Pick Which (Exam Hint):** Pick the option that buffers `input_json_delta` per `event.index` until `content_block_stop` when debugging broken streaming tool calls. When adaptive thinking and long-session pruning appear together, keep `ThinkingBlock` signatures verbatim in history and prune stale tool payloads with `clear_tool_uses_20250919` rather than stripping reasoning blocks or adding `compact-2026-01-12`.

</details>

---

## 7. Self-Check & Exam-Day Memory Hook

- **Consume streams until `message_stop`:** Always keep reading the `SSE` loop until `message_stop` arrives, because breaking on `content_block_stop` silently drops the `text` block that follows an adaptive `thinking` block.
- **Buffer tool JSON per `event.index`:** Collect `input_json_delta` fragments into a separate buffer for each block index and call `json.loads()` only on `content_block_stop` so partial chunks never crash tool parsing.
- **Preserve `ThinkingBlock` signatures verbatim:** When `stop_reason` is `"tool_use"`, append `final_message.content` unchanged and answer every `tool_use.id` with a `tool_result` block so the next turn does not fail with `HTTP 400`.
- **Fail fast on non-retryable errors:** Never retry `HTTP 400` client errors or `HTTP 429` responses carrying `enforced_spend_limit_reached`, because retrying permanent bugs or hard billing caps only creates a retry storm.
- **Discard partial output after mid-stream errors:** If an `event: error` arrives (such as `529`) or the stream closes before `message_stop`, throw away all buffered output from that attempt and retry with exponential backoff and jitter.
- **Separate incompatible compaction betas:** Prune stale tool payloads with `clear_tool_uses_20250919` and optionally pair it with `compact-2026-09-04`, but never combine it with `compact-2026-01-12` because the API always returns `HTTP 400`.
- **Protect exact values and reset on topic switches:** Pin IDs, dollar amounts, and hard constraints in a `<case_facts>` block inside `system` so compaction never rounds them, and use `/clear` instead of compacting when switching to an unrelated task.

**Exam-Day Memory Hook:** *"Wait for `message_stop`, buffer tool JSON by index, fail fast on hard caps, discard partial error streams, and never mix `compact-2026-01-12` with `clear_tool_uses_20250919`."*
