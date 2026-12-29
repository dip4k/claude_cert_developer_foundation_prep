# 🔄 Deep-Dive Scenario: Multi-Turn Tool Loops, `stop_reason` & Escalation Handoffs (`CCDV-F v1.1`)

> 🔗 **Cross-Domain Synthesis:** Connects **Domain 1 (`D1.1`, `D1.3`)**, **Domain 2 (`D2.1`)**, and **Domain 8 (`D8.1`)** by combining the Messages Application Programming Interface (`API`) `tool_use` loop, all 5 `stop_reason` branches, parallel tool results, and deterministic human escalation handoffs.

---

## 1. The Big Picture (In Plain English)

A large share of Claude Certified Developer – Foundations (`CCDV-F` `v1.1`) debugging questions center on the **multi-turn tool loop**. Common exam bugs happen when Claude requests two tools in one turn and your code returns only one `tool_result`, when your loop hits `max_tokens` or `refusal` and tries to parse truncated JavaScript Object Notation (`JSON`), or when an agent guesses on an out-of-policy refund instead of escalating to a human.

**Everyday Analogy — A Drive-Thru Order Ticket with Matching Receipt Numbers:**
If the kitchen (`Claude`) hands you two numbered tickets (`tool_use_id: "t1"` and `"t2"`), your runner (`Python loop`) must bring back **both** numbered bags (`tool_result` for `"t1"` and `"t2"`) in the very next handoff. You should never skip one ticket, never insert a separate customer note in between, and never hand back an unnumbered bag.

- **Domains Tested (`CCDV-F v1.1`):**
  - **Domain 1 (`17%`):** Covers `D1.1` (escalation and approval boundaries) and `D1.3` (tool-use loop termination).
  - **Domain 2 (`20%`):** Covers `D2.1` (all 5 `stop_reason` values and `tool_use` to `tool_result` message pairing).
  - **Domain 8 (`10%`):** Covers `D8.1` (parallel tool results, `is_error`, and approval gates).

---

## 2. Core Terminology & Study-Guide Anchor

Before diving into the synthesis flow, review the foundational `stop_reason` table, `tool_choice` constraints, and Model Context Protocol (`MCP`) error conventions in these companion guides:
- [D1 Study Guide](../Domain-Study-Guides/D1-Agents-and-Workflows.md) covers bounded loops (`max_turns`), escalation triggers, and approval boundaries.
- [D2 Study Guide](../Domain-Study-Guides/D2-Applications-and-Integration.md) covers all 5 `stop_reason` values, `ThinkingBlock` preservation, and `tool_use` to `tool_result` pairing.
- [D8 Study Guide](../Domain-Study-Guides/D8-Tools-and-MCP.md) covers parallel tool calls, `disable_parallel_tool_use`, and the difference between `is_error` and `MCP` `isError`.
- [Quick-Reference.md](../Cheat-Sheets/Quick-Reference.md) and [Scenarios.md](./Scenarios.md) (`S01`, `S04`, `S05`, and `S22`) provide fast lookup tables and single-domain drills.

---

## 3. How the System Works (`stop_reason` & Tool-Loop State Machine)

```mermaid
---
config:
  fontFamily: "Arial, sans-serif"
  flowchart:
    padding: 16
---
flowchart TD
    Call["messages.create()"] --> Stop{"Inspect stop_reason"}
    Stop -->|"end_turn"| Done["Return Final Answer"]
    Stop -->|"stop_sequence"| Done
    Stop -->|"max_tokens"| Trunc["Truncated: Do NOT parse\npartial JSON; handle limit"]
    Stop -->|"refusal"| Ref["Safety Refusal:\nLog & safe fallback"]
    Stop -->|"pause_turn"| Pause["Replay Assistant Turn\nUnchanged to Resume"]
    Pause --> Cap
    Stop -->|"tool_use"| Exec["Execute ALL tool_use\nblocks in assistant turn"]
    Exec --> Pair["Append 1 user msg with\nALL matching tool_result IDs"]
    Pair --> Cap{"turns < max_turns?"}
    Cap -->|"Yes"| Call
    Cap -->|"No"| Esc["Escalate to Human\n(Structured Handoff)"]
```

1. **Inspect `response.stop_reason` before reading content (`D2.1`):** Always branch on `response.stop_reason` before extracting text or parsing structured output. Return the final answer on `"end_turn"` or `"stop_sequence"`, return a truncation status without parsing `JSON` on `"max_tokens"`, return a safe fallback on `"refusal"`, and replay the assistant turn unchanged on `"pause_turn"` so a paused server-side tool loop can resume. Checking `stop_reason` first works because the Messages API explicitly tells you why generation stopped, whereas assuming every response is complete triggers crashes on cut-off `JSON` or exposes unsafe partial handling on the exam.
2. **Preserve `response.content` verbatim (`D2.1`):** When the loop continues after `"tool_use"` or `"pause_turn"`, append `{"role": "assistant", "content": response.content}` to your conversation history without editing, filtering, or converting the blocks to plain text. This works because the API relies on the exact returned block list to keep `ThinkingBlock` signatures and every `tool_use` identifier intact across turns. If you strip thinking blocks or rebuild the assistant message manually, you break signature verification and lose the exact identifiers that the next request must reference.
3. **Return every `tool_result` in one `user` message (`D2.1`, `D8.1`):** Execute every `tool_use` block from the assistant turn and send all matching `tool_result` blocks together inside the very next `user` message, setting snake_case `"is_error": True` when a tool execution fails. This works because the Messages API enforces a strict one-to-one contract between each `tool_use.id` in the assistant turn and a corresponding `tool_result.tool_use_id` in the following `user` turn. Omitting even one identifier, splitting results across multiple `user` messages, inserting an unrelated message in between, or using `MCP` camelCase `isError` instead of snake_case `is_error` causes a Hypertext Transfer Protocol (`HTTP`) `400` error or silent error-handling bugs.
4. **Enforce deterministic escalation and turn caps (`D1.1`, `D1.3`):** Check high-risk or out-of-policy tool requests in application code before running them (for example, halting refunds over `$500`) and wrap the entire loop in a fixed `max_turns` bound that returns a structured human handoff payload when reached. Deterministic checks work because Python code enforces hard policy and cost limits regardless of what the model outputs. If you rely only on system prompt wording or leave the loop unbounded, a stubborn prompt or unexpected tool loop can trigger unauthorized actions, runaway latency, and wasted tokens.

---

## 4. Scenario-Specific Code Delta: Bounded Loop & Policy Escalation (`D1.1`, `D2.1`, `D8.1`)

For the full `Anthropic` client setup and tool schemas, see [D2 Study Guide](../Domain-Study-Guides/D2-Applications-and-Integration.md). The scenario-specific delta below shows the exact multi-turn loop combining all 5 `stop_reason` branches, 1-to-1 parallel `tool_result` pairing, and a deterministic `$500` escalation gate:

```python
def run_support_loop(client, messages: list[dict], tools: list[dict], max_turns: int = 6) -> dict:
    for turn in range(1, max_turns + 1):
        # Sonnet 5.5 defaults to effort="high"; size max_tokens generously (e.g., 4096+) to avoid truncation.
        resp = client.messages.create(
            model="claude-sonnet-5-5", max_tokens=4096, thinking={"type": "adaptive"}, tools=tools, messages=messages
        )
        if resp.stop_reason in ("end_turn", "stop_sequence"):
            return {"status": "completed", "answer": "".join(b.text for b in resp.content if b.type == "text")}
        if resp.stop_reason == "max_tokens":
            return {"status": "truncated", "action": "Increase max_tokens or split input."}
        if resp.stop_reason == "refusal":
            return {"status": "refused", "answer": "Unable to fulfill this request safely."}
        if resp.stop_reason == "pause_turn":
            # Server-side tool loop paused; replay assistant turn unchanged without adding a user message.
            messages.append({"role": "assistant", "content": resp.content})
            continue

        messages.append({"role": "assistant", "content": resp.content})  # Preserves ThinkingBlock signatures verbatim
        tool_results = []
        for b in (blk for blk in resp.content if blk.type == "tool_use"):
            if b.name == "issue_refund" and float(b.input.get("amount", 0)) > 500.0:
                return {"status": "escalated", "reason": "Refund exceeds $500 limit.", "order_id": b.input.get("order_id")}
            out, is_err = run_tool(b.name, b.input)  # Your deterministic dispatcher
            tool_results.append({"type": "tool_result", "tool_use_id": b.id, "content": out, "is_error": is_err})
        messages.append({"role": "user", "content": tool_results})  # ALL matching IDs in ONE user message
    return {"status": "escalated", "reason": f"Exceeded max_turns={max_turns}"}
```

**Step-by-step code walkthrough:**
- **Bounded loop header (`for turn in range(1, max_turns + 1):` and final `return`):** Runs at most `max_turns` iterations and returns a structured escalation payload if the limit is exhausted. This prevents runaway agent loops and unbounded token spend when a tool keeps returning unclear results.
- **Generous output budget (`max_tokens=4096` with `thinking={"type": "adaptive"}`):** Gives `claude-sonnet-5-5` enough room to finish both its internal thinking (which defaults to `effort="high"`) and its visible response or tool arguments. This prevents premature `"max_tokens"` truncation that breaks downstream parsers.
- **Terminal `stop_reason` checks (`"end_turn"`, `"stop_sequence"`, `"max_tokens"`, `"refusal"`):** Handles normal completion, token-limit truncation, and safety refusals before touching tool execution logic. This prevents the classic bug of calling `json.loads()` on half-written output or retrying a safety refusal as if it were a transient failure.
- **Paused server-side loop replay (`if resp.stop_reason == "pause_turn":`):** Appends the assistant turn unchanged and calls `continue` without adding a fake `user` message. This prevents breaking the message sequence when the API pauses a server-side tool loop mid-flight.
- **Verbatim assistant history (`messages.append({"role": "assistant", "content": resp.content})`):** Saves the exact block objects returned by the SDK before processing tool calls. This prevents stripping `ThinkingBlock` signatures or altering `tool_use` identifiers required on the next turn.
- **Deterministic policy gate (`if b.name == "issue_refund" and float(b.input.get("amount", 0)) > 500.0:`):** Intercepts out-of-policy refund amounts in Python before `run_tool` is ever invoked and returns an escalation dictionary with the `order_id`. This prevents unauthorized financial actions that prompt-only guardrails cannot guarantee.
- **Batched `tool_results` list with `is_error`:** Loops through every `tool_use` block, records `"tool_use_id": b.id` and snake_case `"is_error": is_err`, and appends a single `user` message after the loop completes. This prevents the `HTTP 400` pairing error caused by dropping a parallel tool call or splitting results across separate `user` turns.

**Sequential & Thinking Constraint (`D2.1`, `D8.1`):** To force at most one tool call per turn for serial downstream systems, pass `tool_choice={"type": "auto", "disable_parallel_tool_use": True}`. When `thinking={"type": "adaptive"}` is enabled, `tool_choice` only permits `"auto"` or `"none"`. Passing `"any"` or a forced tool name alongside thinking returns `HTTP 400`.

---

## 5. Cross-Domain Synthesis Practice Questions

For single-domain Server-Sent Events (`SSE`) streaming and runaway-loop scenarios, see `S04` and `S05` in [Scenarios.md](./Scenarios.md). Try these cross-domain synthesis questions before revealing the answers:

### Q1. `HTTP 400` on the Turn After Parallel Tool Calls
In turn 1, Claude returns two `tool_use` blocks (`id="toolu_1"` and `id="toolu_2"`). Your loop executes `toolu_1`, appends a `user` message with only `toolu_1`'s `tool_result`, and calls `messages.create()`, receiving `HTTP 400`. Why?

- **A)** Claude cannot emit two `tool_use` blocks in one turn.
- **B)** Every `tool_use` block in an assistant turn must have a matching `tool_result` (by `tool_use_id`) in the immediately following `user` message.
- **C)** `tool_result` must use camelCase `isError` in the Messages API.
- **D)** You must set `temperature=0.0` when using tools.

<details>
<summary>Show Answer & Explanation</summary>

- **Domain & Main Topic:** `D2.1` & `D8.1` (Messages API Tool-Use Pairing)
- **Why Correct (`B`):** The Messages API requires a strict one-to-one `tool_result` for every `tool_use.id` returned in the preceding assistant message, and all of those results must arrive together inside the immediately following `user` message. Because the loop returned only `toolu_1` and left `toolu_2` unanswered, the API rejected the request with `HTTP 400`.
- **Why Other Options Are Incorrect:**
  - **A is wrong:** This option sounds plausible if you assume models only run one tool per turn, but parallel tool calls (`2+` `tool_use` blocks in a single assistant turn) are standard behavior in the Messages API.
  - **C is wrong:** This is a common cross-protocol mix-up because Model Context Protocol (`MCP`) tool payloads use camelCase `isError`. Inside the Messages API `tool_result` block, however, the required field name is snake_case `is_error`, and the question's bug is a missing `tool_use_id` anyway.
  - **D is wrong:** Setting `temperature=0.0` sounds like a way to make tool calling more deterministic, but `temperature=0.0` actually returns `HTTP 400` on `4.7+` and `5.x` models and has nothing to do with `tool_result` pairing.
- **When to Pick Which (Exam Hint):** Whenever a question describes an `HTTP 400` error on the very next API call after `stop_reason="tool_use"`, inspect the following `user` message first for a missing, duplicated, or mismatched `tool_use_id`, or for tool results accidentally split across two `user` messages.

</details>

---

### Q2. `HTTP 400` When Forcing a Tool With Adaptive Thinking
An engineer enables `thinking={"type": "adaptive"}` alongside `tool_choice={"type": "any"}` to guarantee Claude calls a tool on turn 1, and receives `HTTP 400`. What is the fix?

- **A)** Keep `tool_choice={"type": "any"}` and add `budget_tokens=2048`.
- **B)** Use `tool_choice={"type": "auto"}` (or disable thinking if forced tool selection is strictly required).
- **C)** Switch `is_error` to `isError` in the request.
- **D)** Retry the `400` error with exponential backoff.

<details>
<summary>Show Answer & Explanation</summary>

- **Domain & Main Topic:** `D2.1` & `D5.1` (`tool_choice` and Thinking Constraints)
- **Why Correct (`B`):** When extended or adaptive thinking is enabled, the Messages API only permits `tool_choice` values of `"auto"` or `"none"`. Forced tool selection modes such as `"any"` or naming a specific `"tool"` conflict with thinking and trigger `HTTP 400`, so the valid fix is switching to `"auto"` or turning thinking off if a forced tool call is mandatory.
- **Why Other Options Are Incorrect:**
  - **A is wrong:** Adding `budget_tokens` looks tempting if you recall older manual thinking examples, but `budget_tokens` also returns `HTTP 400` on `4.7+` and `5.x` models, and `tool_choice={"type": "any"}` remains invalid while thinking is enabled.
  - **C is wrong:** This confuses tool-result error formatting with request configuration. The `is_error` flag belongs inside a `tool_result` block sent after a tool executes, not in the initial `tool_choice` request parameter.
  - **D is wrong:** Exponential backoff is helpful for transient rate limits or server errors, but an `HTTP 400` caused by incompatible request parameters is deterministic and will fail identically on every retry.
- **When to Pick Which (Exam Hint):** When a question combines thinking mode with `tool_choice` and hits `HTTP 400`, remember that thinking only allows `"auto"` or `"none"`. Eliminate any option that keeps `"any"`, forces a specific tool name, or retries a `400` validation error.

</details>

---

## 6. Self-Check & Exam-Day Memory Hook

- **Pair every parallel `tool_use` in one `user` message (`D2.1`, `D8.1`):** Always return a matching `tool_result` for every `tool_use_id` in the immediately following `user` turn so you never trigger an `HTTP 400` pairing error.
- **Use snake_case `is_error` in the Messages API (`D2.1`, `D8.1`):** Reserve camelCase `isError` for `MCP` server payloads and use snake_case `is_error` inside Messages API `tool_result` blocks so error signaling stays valid.
- **Preserve `response.content` unchanged across turns (`D2.1`):** Append the assistant's returned content blocks verbatim to keep `ThinkingBlock` signatures and `tool_use` identifiers intact.
- **Restrict `tool_choice` to `"auto"` or `"none"` with thinking (`D2.1`, `D5.1`):** Never pair `"any"` or a forced tool name with adaptive or extended thinking, because forced tool selection returns `HTTP 400`.
- **Never parse `JSON` when `stop_reason` is `"max_tokens"` (`D2.1`):** Branch on `stop_reason` before reading content so truncated outputs never crash your parser or trigger corrupt downstream actions.
- **Enforce turn caps and policy gates in code (`D1.1`, `D1.3`):** Bound loops with `max_turns` and intercept out-of-policy actions with a deterministic structured human escalation payload so prompts cannot cause runaway spend or unauthorized actions.
