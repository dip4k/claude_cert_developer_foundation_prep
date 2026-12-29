# 💰 Deep-Dive Scenario: Prompt Caching, Model Tiers & Cost Cliffs (`CCDV-F v1.1`)

> 🔗 **Cross-Domain Synthesis:** This guide unifies `S15` (`D5.2`) and `S16` (`D5.3`) in [`Scenarios.md`](./Scenarios.md) with Message Batches stacking (`D2.1`) into a visual cost-optimization playbook with Python 3.12+ examples and worked token math.

---

## 1. The Big Picture (In Plain English)

Teams often add `cache_control` breakpoints and still see `0%` cache hits, or they switch long prompts to `claude-haiku-5-5` expecting lower bills only to watch costs surge. On the Claude Certified Developer – Foundations (`CCDV-F`) `v1.1` exam, cost optimization requires checking the exact prefix order, model-specific minimum token floors, cache-busting parameters, and prompt-length price cliffs.

**Everyday Analogy — A Reusable Rubber Stamp vs. Re-Typing Every Form:**
Prompt caching is like pre-inking a shared rubber stamp for the top of 1,000 forms. If you put today's date *above* the shared paragraph, or if you change the ink color (`output_config.effort`) on every form, the stamp never matches. As a result, you pay a `1.25x` to `2.0x` setup fee for zero reuse.

- **Domains Tested (`CCDV-F v1.1`):**
  - **Domain 5 (`12%`):** `D5.2` covers model tier selection and the `claude-haiku-5-5` `5x` price cliff above `100K` tokens. `D5.3` covers single, layered, and rolling breakpoints, exact minimum token floors, and cache invalidation rules.
  - **Domain 2 (`20%`):** `D2.1` covers stacking prompt caching with the `50%` Message Batches discount.

### Top 3 `CCDV-F v1.1` Mistakes to Watch Out For
1. **Putting `cache_control` after per-request user text:** Any byte change before a breakpoint produces `0%` cache reads. Static prefixes must appear in exact `tools`, then `system`, then `messages` order.
2. **Ignoring the 4 exact token floors:** A `1,500`-token prefix caches on `claude-sonnet-5-5` because its floor is `512` tokens, but it **never** activates on `claude-opus-4-7` (which has a `2,048`-token floor) or `claude-opus-4-5` (which has a `4,096`-token floor).
3. **Sending prompts longer than `100K` tokens to `claude-haiku-5-5`:** Crossing `100K` tokens on `claude-haiku-5-5` triggers a **`5x` price cliff**. Route prompts longer than `100K` tokens to `claude-sonnet-5-5` instead.

---

## 2. Core Terminology & Study-Guide Anchor

- **Authoritative References:**
  - Read the [D5 Model Selection & Optimization Study Guide](../Domain-Study-Guides/D5-Model-Selection-and-Optimization.md) for the complete 4-tier cache token floor table (`512`, `1,024`, `2,048`, and `4,096` tokens), the `5m` versus `1h` Time-To-Live (`TTL`) multipliers, and the full invalidation rules.
  - Read the [D2 Applications & Integration Guide](../Domain-Study-Guides/D2-Applications-and-Integration.md) for asynchronous Message Batches (`D2.1`).
  - Read [Quick-Reference.md](../Cheat-Sheets/Quick-Reference.md) for exam-day token formulas.
- **Related Scenarios:** Review `S15` and `S16` in [`Scenarios.md`](./Scenarios.md) for focused single-domain drills.

---

## 3. How the System Works (Cost & Cache Decision Flow)

```mermaid
---
config:
  fontFamily: "Arial, sans-serif"
  flowchart:
    padding: 16
---
flowchart TD
    P1["1. Assemble Cacheable Prefix\nTools -> System -> Messages\n+ Meet Model Floor"] --> P2["2. Pin Effort & Citations\nSave 0.1x / 0.05x Reads\n(+ 50% Batch if Async)"]
    P2 --> TIER{"3. Total Prompt\n<= 100K Tokens?"}
    TIER -->|"Yes (Simple / Routing)"| H["Haiku 5.5\n(1x Base Rate)"]
    TIER -->|"No (> 100K Threshold)"| S["Sonnet 5.5\n(Avoid 5x Haiku Cliff)"]
```

### Step-by-Step Walkthrough

1. **Assemble the cacheable prefix in exact order and clear the model floor.** Place all static tool definitions first, static system policy text second, and changing per-request user messages last. Put your `cache_control` breakpoints at the end of those stable sections so Anthropic can hash the exact same leading bytes on every request and skip recomputing them. If you place dynamic text such as a timestamp or user question before a breakpoint, or if the static prefix falls below the target model's minimum token floor (`512`, `1,024`, `2,048`, or `4,096` tokens), caching will silently fail and return zero cache reads while still costing you full input rates.
2. **Pin cache-key parameters and stack Message Batches when work is asynchronous.** Keep `output_config.effort`, `citations`, and `tool_choice` identical across every request that shares a prefix so cached blocks remain valid for discounted reads (`0.1x` or `0.05x` base input cost). If the job does not need a live response and allows non-Zero-Data-Retention processing, submit it through the Message Batches API to stack an additional `50%` discount on top of those cache savings. On the exam, a common trap is toggling `output_config.effort` between turns to save thinking tokens, which actually busts the entire cache key and drives up total input cost.
3. **Check whether the total prompt exceeds `100K` tokens before choosing a model tier.** Count your full prompt length up front and route simple, short prompts of `100K` tokens or fewer to `claude-haiku-5-5` at its `1x` base rate. Once a prompt crosses the `100K`-token threshold, switch the request to `claude-sonnet-5-5` instead. Sending prompts longer than `100K` tokens to `claude-haiku-5-5` triggers a `5x` price cliff, which is one of the highest-impact cost traps tested in Domain 5 (`D5.2`).

---

## 4. Usage Flow 1: Layered Breakpoints & Usage Verification (`D5.3`)

**Scenario Delta:** An assistant sends `1,800` tokens of static tools and policy before a unique `200`-token user query. Place `cache_control` in `tools`, then `system`, then `messages` order, keep `output_config.effort` constant, and sum all three input counters (`input_tokens`, `cache_creation_input_tokens`, and `cache_read_input_tokens`) to verify that `cache_read_input_tokens` is greater than zero.

```python
from typing import Any
from anthropic import Anthropic


def query_with_layered_cache(
    client: Anthropic, static_tools: list[dict[str, Any]], static_policy: str, user_question: str
) -> dict[str, Any]:
    """Place cache_control breakpoints in exact Tools -> System -> Messages order."""
    cached_tools = [*static_tools[:-1], {**static_tools[-1], "cache_control": {"type": "ephemeral"}}]
    response = client.messages.create(
        model="claude-sonnet-5-5",  # 512-token floor; avoids Haiku >100K 5x cliff
        max_tokens=1024,
        output_config={"effort": "low"},  # Keep constant across turns or cache busts
        tools=cached_tools,
        system=[{"type": "text", "text": static_policy, "cache_control": {"type": "ephemeral"}}],
        messages=[{"role": "user", "content": user_question}],
    )
    usage = response.usage
    cache_read = getattr(usage, "cache_read_input_tokens", 0) or 0
    cache_created = getattr(usage, "cache_creation_input_tokens", 0) or 0
    total_in = usage.input_tokens + cache_created + cache_read
    return {"total_input_tokens": total_in, "cache_read_tokens": cache_read}
```

### Step-by-Step Code Walkthrough

- **`cached_tools = [*static_tools[:-1], {**static_tools[-1], "cache_control": {"type": "ephemeral"}}]`:** Copies the tool list and attaches a `cache_control` breakpoint only to the last static tool definition. This caches the entire `tools` block without mutating the caller's list, and it prevents the exam bug of omitting tools from the prefix or putting dynamic content ahead of them.
- **`model="claude-sonnet-5-5"`:** Selects a model with a `512`-token minimum cache floor so the `1,800`-token static prefix activates caching immediately. It also prevents the `>100K`-token `5x` price cliff that happens when long prompts are routed to `claude-haiku-5-5`.
- **`output_config={"effort": "low"}`:** Pins the effort level to a fixed value across requests. Because `output_config.effort` is part of the cache key, changing it from turn to turn invalidates cached blocks even when the prompt text stays identical.
- **`system=[{"type": "text", "text": static_policy, "cache_control": {"type": "ephemeral"}}]`:** Places the second layered breakpoint at the end of the static policy block, while keeping the dynamic `user_question` inside `messages` afterward. This prevents the common bug of putting changing user text before a breakpoint, which would wipe out all cache hits.
- **`cache_read`, `cache_created`, and `total_in`:** Safely reads `cache_read_input_tokens` and `cache_creation_input_tokens` (defaulting missing or `None` values to `0`) and adds them to `usage.input_tokens`. This prevents the measurement bug of checking only `usage.input_tokens` and undercounting total billed input tokens or missing a silent `0%` cache hit rate.

**Three High-Frequency Caching Traps:**
- **`20`-block lookback limit:** Prefix matching scans backward up to **`20` content blocks** from a `cache_control` breakpoint. Place explicit breakpoints closer to stable boundaries when you have long tool lists or long message histories so older blocks do not fall outside the scan window.
- **Non-increasing `TTL` rule (`HTTP 400`):** Always place `"1h"` breakpoints **before** `"5m"` breakpoints in `tools`, then `system`, then `messages` order. Putting a `"5m"` breakpoint (or default `"5m"` automatic caching) ahead of a `"1h"` breakpoint returns a Hypertext Transfer Protocol (`HTTP`) `400` error.
- **Zero-cost preflight:** Call `client.messages.count_tokens(...)` before sending live traffic to verify that your static prefix clears the target model's exact minimum token floor (`512`, `1,024`, `2,048`, or `4,096` tokens).

See the [D5 Study Guide](../Domain-Study-Guides/D5-Model-Selection-and-Optimization.md) for the full `usage` payload breakdown and all 4 model-specific token floors.

---

## 5. Usage Flow 2: Rolling Breakpoints & Batch Stacking (`D2.1`, `D5.3`)

- **25-Turn Agent (Rolling Breakpoint):** Move a single `cache_control` breakpoint onto the last content block of the latest stable turn in `messages`, staying within Anthropic's 4-breakpoint limit. On turn `25`, turns `1` through `24` are served from cache instead of being re-billed as uncached input.
- **Overnight Non-Zero-Data-Retention (`Non-ZDR`) Backlog:** Combine **Message Batches** (which gives a `50%` discount) with **5-minute prompt caching** (which bills cache reads at `0.1x` the base input rate). The table below shows the worked cost math for `100` requests that share a `1,800`-token static rubric followed by `200` dynamic tokens per request.

| Configuration | Request 1 Cost Units | Requests 2–100 Cost Units | Total Cost Units |
|---|---|---|---|
| **Realtime, No Cache** | `2,000` | `99 × 2,000 = 198,000` | **`200,000`** |
| **Realtime + 5m Cache (`0.1x` read)** | `(1,800 × 1.25) + 200 = 2,450` | `99 × (180 + 200) = 37,620` | **`40,070`** (`80%` saved) |
| **Message Batches (`50%`) + 5m Cache** | `2,450 × 0.5 = 1,225` | `37,620 × 0.5 = 18,810` | **`20,035`** (`90%` saved) |

---

## 6. Practice Questions (Try Before Peeking!)

### Q1. Diagnosing `0` Cache Reads Across Token Floors and `effort` Toggling
A `claude-opus-4-7` service has a `1,500`-token static `Tools + System` prefix with `cache_control` at the end of `system`, yet logs `0` cache reads. A team also plans to toggle `output_config.effort` between `"low"` and `"high"` per turn once caching works. What two issues must be fixed?

- **A)** `1,500` tokens is below `claude-opus-4-7`'s **`2,048`-token** floor, and toggling **`output_config.effort`** invalidates cached blocks across turns.
- **B)** `tools` must come after `system`, and `temperature=0.0` is required for caching.
- **C)** Switching `TTL` from `5m` to `1h` lowers the floor to `512` tokens and ignores `effort` changes.
- **D)** `claude-opus-4-7` does not support prompt caching on `system` blocks.

<details>
<summary>Show Answer & Explanation</summary>

- **Domain & Main Topic:** `D5.3` (Cost Diagnosis — Token Floors & Cache Invalidation)
- **Why Correct (`A`):** `claude-opus-4-7` requires at least **`2,048` tokens** in the prefix before caching activates, so a `1,500`-token prefix never creates or reads cached blocks. In addition, `output_config.effort` is part of the cache key, which means toggling it between `"low"` and `"high"` invalidates cached blocks across turns even when the prompt text itself does not change.
- **Why Other Options Are Incorrect:**
  - **B is wrong:** This option looks tempting because developers often reorder prompt sections or try to make outputs deterministic when debugging caching. However, the required prefix order is `tools`, then `system`, then `messages` (not `system` before `tools`), and passing `temperature=0.0` returns `HTTP 400` on Claude `4.7+` and `5.x` models.
  - **C is wrong:** Longer cache lifetimes can sound like a more permissive setting that relaxes constraints. In reality, switching `TTL` from `5m` to `1h` only changes how long cached entries live and their write multiplier. It never lowers a model's minimum token floor or bypasses `output_config.effort` invalidation.
  - **D is wrong:** When cache reads stay at zero, teams sometimes assume the model simply does not support caching on `system` blocks. That assumption is false because `claude-opus-4-7` fully supports prompt caching on `system` blocks as soon as the prefix meets the `2,048`-token floor.
- **When to Pick Which (Exam Hint):** Whenever a question reports `0` cache reads, check the 4 model-specific minimum token floors (`512`, `1,024`, `2,048`, and `4,096` tokens) first, and verify that `output_config.effort`, `citations`, and `tool_choice` stay constant across cached turns.

</details>

---

### Q2. Routing `130K`-Token Threads & Stacking Batch Discounts
A support platform routes both live `130K`-token escalations and an overnight `Non-ZDR` backlog of `10,000` archived tickets (sharing a `2,500`-token rubric) to `claude-haiku-5-5`, causing live spend to surge. What two changes optimize cost?

- **A)** Keep `130K`-token live threads on `claude-haiku-5-5` with `effort="max"` and disable caching.
- **B)** Route `> 100K`-token live escalations to **`claude-sonnet-5-5`** (avoiding Haiku's `5x` cliff), and process the overnight `Non-ZDR` backlog with **Message Batches (`50%`) + Prompt Caching**.
- **C)** Move the live router to Message Batches (`24h` SLA) and keep `130K`-token threads on Haiku `5.5`.
- **D)** Put per-ticket user text *before* the `2,500`-token rubric in `system`.

<details>
<summary>Show Answer & Explanation</summary>

- **Domain & Main Topic:** `D5.2`, `D5.3`, & `D2.1` (Model Tier Cliffs & Batch + Cache Stacking)
- **Why Correct (`B`):** Crossing `100K` tokens on `claude-haiku-5-5` triggers a **`5x` price cliff**, so moving `130K`-token live escalations to `claude-sonnet-5-5` eliminates that surge while delivering stronger reasoning. At the same time, the overnight `Non-ZDR` backlog is asynchronous and shares a static `2,500`-token rubric, so combining the `50%` Message Batches discount with prompt caching (`0.1x` read rate) delivers up to `90%` savings.
- **Why Other Options Are Incorrect:**
  - **A is wrong:** Keeping `130K`-token threads on `claude-haiku-5-5` looks simple if you assume Haiku is always the cheapest tier. In practice, you still hit the `>100K` `5x` price cliff, raising effort to `"max"` adds thinking token cost, and disabling caching forfeits repeat-prefix savings.
  - **C is wrong:** Message Batches is tempting because it offers a `50%` discount. However, it is asynchronous with a Service Level Agreement (`SLA`) of up to `24` hours, so it violates live routing latency requirements, and keeping `130K`-token threads on `claude-haiku-5-5` still triggers the `5x` price cliff.
  - **D is wrong:** Placing dynamic ticket text inside `system` might seem like a way to group all ticket context together. Because prompt caching matches prefixes strictly from the beginning, putting changing per-ticket text ahead of the static `2,500`-token rubric breaks prefix matching and drops cache hits to `0%`.
- **When to Pick Which (Exam Hint):** Pick `claude-sonnet-5-5` whenever a prompt exceeds `100K` tokens instead of leaving it on `claude-haiku-5-5`, and reserve the Message Batches plus prompt caching combination for asynchronous `Non-ZDR` workloads that can tolerate delayed completion.

</details>

---

## 7. Self-Check & Exam-Day Memory Hook

- **Keep exact prefix order:** Always assemble static content in `tools`, then `system`, then `messages` order before adding changing per-request user text. Putting dynamic bytes ahead of a `cache_control` breakpoint breaks prefix matching and causes `0%` cache reads.
- **Verify the 4 minimum token floors:** Check your static prefix size with `client.messages.count_tokens(...)` against the model's exact floor (`512`, `1,024`, `2,048`, or `4,096` tokens) before expecting cache hits. A `1,500`-token prefix caches on `claude-sonnet-5-5` (`512` floor) but silently fails on `claude-opus-4-7` (`2,048` floor).
- **Order `TTL` values from longest to shortest:** Always place `"1h"` breakpoints before `"5m"` breakpoints in `tools`, then `system`, then `messages` order. Reversing that order triggers an `HTTP 400` error.
- **Pin cache-key parameters across turns:** Keep `output_config.effort`, `citations`, and `tool_choice` identical between requests that share a cached prefix. Toggling any of them invalidates cached blocks even when the prompt text has not changed.
- **Respect the `20`-block lookback window:** Prefix matching scans backward at most `20` content blocks from each `cache_control` breakpoint. Place explicit breakpoints near stable boundaries in long tool lists or multi-turn conversations so earlier content stays inside the scan window.
- **Avoid the `claude-haiku-5-5` `5x` price cliff:** Never send prompts longer than `100K` tokens to `claude-haiku-5-5`. Route those longer prompts to `claude-sonnet-5-5` instead.
- **Stack Message Batches with caching for async `Non-ZDR` jobs:** For overnight or offline workloads that do not require Zero Data Retention or real-time latency, combine the `50%` Message Batches discount with prompt caching (`0.1x` read rate) to reduce input spend by up to `90%`.

**Exam-Day Memory Hook:** *"Order prefixes `tools`, then `system`, then `messages`. Clear the model's token floor (`512`, `1,024`, `2,048`, or `4,096`). Keep `effort`, `citations`, and `tool_choice` pinned. Never feed `claude-haiku-5-5` over `100K` tokens. Stack Message Batches with prompt caching for async `Non-ZDR` backlogs."*
