# 💰 Domain 5: Model Selection and Optimization (`12%`)

🎯 **Blueprint Target:** Domain 5 accounts for approximately 7 of the 60 scored items on the Claude Certified Developer — Foundations (`CCDV-F` `v1.1`) exam.
🔑 **Named Skills (`v1.1`):** This domain tests `Generation Mechanics and Model Options`, `Model Tier Selection and Release Planning`, and `Cost Diagnosis and Optimization`.
🗺️ **Reference Map:** See [Coverage Matrix](../Coverage-Matrix.md) and [One-Doc Master Notes](../Refreshers/CCDV-F-One-Doc-Master-Notes.md).

---

## 1. Exam Scope & Objective Coverage Map

Domain 5 accounts for **12%** of scored items on the Claude Certified Developer – Foundations (`CCDV-F` `v1.1`) exam. Every question in this domain tests whether you can reason quantitatively about token economics, generation parameters, model tier trade-offs, and lifecycle cutovers rather than guessing by rule of thumb.

| Official Named Skill (`v1.1`) | Guide Sections | Scenario Practice | Artifact Diagnostics | Question Bank |
|---|---|---|---|---|
| **Generation Mechanics and Model Options** | [Section 3](#3-core-mental-model-token-volume-thinking-budget-and-cache-prefix-economics), [Section 4.1](#41-generation-mechanics-and-model-options), [Section 5.1](#51-hello-world-adaptive-thinking-and-effort-configuration) | [Scenarios.md](../Scenario-Bank/Scenarios.md) | [Diagnostics.md](../Artifact-Diagnostics/Diagnostics.md) | [Questions.md](../Question-Bank/Questions.md) |
| **Model Tier Selection and Release Planning** | [Section 4.2](#42-model-tier-selection-and-release-planning), [Section 6](#6-decision-frameworks--constraint-flip-scenarios) | [Scenarios.md](../Scenario-Bank/Scenarios.md) | [Diagnostics.md](../Artifact-Diagnostics/Diagnostics.md) | [Questions.md](../Question-Bank/Questions.md) |
| **Cost Diagnosis and Optimization** | [Section 4.3](#43-cost-diagnosis-and-layered-prompt-caching), [Section 5.2](#52-production-pattern-validating-layered-and-rolling-cache-breakpoints), [Section 7](#7-failure-modes--troubleshooting) | [Scenarios.md](../Scenario-Bank/Scenarios.md) | [Diagnostics.md](../Artifact-Diagnostics/Diagnostics.md) | [Questions.md](../Question-Bank/Questions.md) |

---

## 2. Prerequisites & Exam Focus

Before studying Domain 5, make sure you are comfortable with Messages API token accounting (`usage` counters, input/output multipliers) and Python `anthropic>=2.14.0`. On `CCDV-F`, this domain tests **quantitative reasoning** across four core areas:
- **🧠 Adaptive thinking:** On `4.7+` and `5.x` models, you must enable `thinking={"type": "adaptive"}` and steer reasoning depth with `output_config.effort` because legacy manual `budget_tokens` and sampling parameters return `HTTP 400` (see [Section 4.1](#41-generation-mechanics-and-model-options)).
- **📈 Price cliffs:** Sending more than `100K` input tokens to `claude-haiku-5-5` triggers a **`5x` input price cliff**, so you should either trim context below `100K` tokens or switch to `claude-sonnet-5-5` for long prompts.
- **⚡ Prompt caching:** Prompt caching requires assembling prefixes in exact `Tools -> System -> Messages` order, meeting the model's minimum token floor (`512`, `1,024`, `2,048`, or `4,096` tokens), and understanding how cache hits bypass Input Tokens Per Minute (`ITPM`) rate limits.
- **🔁 Safe upgrades:** Always gate model cutovers behind a golden evaluation suite and pin exact dated model IDs in production so upstream behavior changes never break formatting or tool calls silently.

---

## 3. Core Mental Model: Token Volume, Thinking Budget, and Cache Prefix Economics

Every Claude API call is governed by **three coupled levers**:
- **📏 Token volume:** The total number of tokens entering and leaving the context window drives both your base input bill and Time To First Token (`TTFT`), because every uncached token must be prefilled before generation begins.
- **🧠 Reasoning depth:** Setting `output_config.effort` controls how many internal thinking tokens Claude allocates per request, which directly affects output spend (at output-token rates) and end-to-end latency.
- **💵 Model tier:** Choosing between `Haiku`, `Sonnet`, `Opus`, and `Fable` determines the per-token rate, the cache-read multiplier, and whether long prompts hit tier-specific pricing cliffs.

> **⚠️ Watch Out — Single-Lever Traps**
> Switching to `claude-haiku-5-5` while sending `140K` input tokens triggers a **`5x` price cliff**. Turning on adaptive thinking without bounding `effort` or `max_tokens` inflates both latency and output spend.

```mermaid
---
config:
  fontFamily: "Arial, sans-serif"
  flowchart:
    padding: 16
---
flowchart TD
    REQ["Incoming Request"] --> PREFIX["1. Prefix Assembly:\nTools -> System -> Messages"]
    PREFIX --> CACHE{"Exact Byte Match\n>= Model Floor?"}
    CACHE -->|"Yes\n(0.05x or 0.1x)"| TIER["2. Model Tier &\nWindow Check"]
    CACHE -->|"No\n(1.0x or 1.25x)"| TIER
    TIER -->|"Haiku 5.5 > 100K?"| CLIFF["5x Input Price Cliff\n-> Trim or Sonnet 5.5"]
    CLIFF --> THINK
    TIER -->|"Within Budget"| THINK["3. Adaptive Thinking\n+ Effort Level"]
    THINK --> OUT["4. Bounded Output\n(max_tokens + format)"]
```

| Dominant Spend Pattern | What `usage` Shows | Right Fix |
|---|---|---|
| **Output-dominated (`5x` rate)** | `2,300` thinking + `420` prose + `80` JSON on small inputs | Lower `output_config.effort`, trim verbose prose, keep `max_tokens` sized for thinking + text |
| **Input-dominated (shared prefix)** | Large static system/tools repeated across requests | Order `Tools -> System -> Messages`, meet floor (`512`/`1,024`/`2,048`/`4,096`), use `1h` before `5m` TTL |
| **`Haiku 5.5` `> 100K` spike** | Base input crosses `100K` tokens (`5x` price jump) | Prune/retrieve below `100K` tokens or route long context to `claude-sonnet-5-5` |

The central habit to build for the exam is **prefix-first thinking**: think of Claude's prompt cache like reading a book from page 1—Claude hashes bytes from the start of `tools`, then `system`, then `messages`. Any byte that changes early in that chain forces Claude to re-read everything after it from scratch, invalidating all downstream cached blocks.

---

## 4. Concepts & Technical Deep Dives

With that prefix-first mental model in place, let us examine the exact API mechanics, pricing cliffs, and caching rules that govern every Domain 5 calculation.

### 4.1 Generation Mechanics and Model Options

#### Why Tokenization, Sampling, and Adaptive Thinking Govern Output Behavior
Generation mechanics govern how Claude tokenizes input, samples the next token, allocates internal reasoning steps, and bounds output length. Understanding these mechanics lets you explain *why* an output varied, *why* latency spiked, or *why* an API call failed with Hypertext Transfer Protocol (`HTTP`) `400`.

#### Tokens and Context Windows (`200K` vs. `1M`)
Claude models process text in subword **tokens** (roughly 3.5–4 characters per token in English, though code, JavaScript Object Notation (`JSON`), and non-English text tokenize more densely; note also that `4.7+` and `5.x` use a newer tokenizer producing **~30% more tokens** than `4.5`). **`Opus 5.5`, `Sonnet 5.5`, and `Haiku 5.5` natively support a `1M`-token context window** (`~555K` English words), whereas older models such as `Haiku 4.5` have a **`200K`-token** window (`64K` output). Exceeding the window with input alone triggers **`400 invalid_request_error: "prompt is too long"`**, while input plus output hitting the window mid-generation ends with **`stop_reason: "model_context_window_exceeded"`**.

A larger context window does **not** make extra tokens free or harmless. Stuffing unneeded history into a `1M` window increases Time To First Token (`TTFT`), raises per-turn input cost, and dilutes attention over critical instructions. Use `1M` windows when the task genuinely requires cross-document synthesis over large payloads, and prune or cache aggressively otherwise.

#### Sampling and Non-Determinism (`temperature`, `top_p`, `top_k`)
When Claude generates text, it scores every possible next token and selects one. On **non-thinking `4.5` and `4.6` requests**, three sampling parameters control how narrowly or broadly the model chooses:
- **`temperature` (`0.0` to `1.0`):** Controls how predictable or varied word choice is. Lower values (`0.0`–`0.2`) keep Claude focused on the most likely tokens for extraction and classification, whereas higher values (`0.7`–`1.0`) allow less-likely tokens to win for creative brainstorming. Under the hood, it scales the raw token scores (logits) before softmax normalization.
- **`top_p` (nucleus sampling) and `top_k`:** Instead of scaling scores, these parameters trim the candidate list. `top_p` keeps only the smallest group of top tokens whose probabilities add up to `p` (for example, `0.9`), while `top_k` caps selection to the top `k` candidates. Adjust **either** `temperature` **or** `top_p`—avoid tuning both simultaneously unless you have a measured evaluation reason.
- **Incompatible with thinking modes, `4.7+`/`5.x`, and API version `2026-10-21`:** `temperature`, `top_p`, and `top_k` are rejected with **`400 invalid_request_error`** on thinking modes, all **`4.7+` and `5.x` models**, and API version **`2026-10-21`**. On `4.7+`/`5.x`, steer depth with `output_config.effort`, enforce JSON via `output_config.format`, and assert required properties in `unittest` rather than exact string equality.
- **Why `temperature=0` Still Has Variance (on non-thinking `4.5`/`4.6`):** Setting `temperature=0` selects the highest-probability token at each step, but **it does not guarantee bitwise determinism**. Parallel Graphics Processing Unit (`GPU`) floating-point reductions are non-associative, and dynamic request batching or Mixture-of-Experts (`MoE`) routing can flip near-tie logits across runs.
  - **When to use `temperature=0`:** Use it on non-thinking `4.5` and `4.6` extraction, classification, and regression evaluations where you want minimal output variance.
  - **When NOT to rely on `temperature=0` alone:** Never rely on `temperature=0` alone for downstream code that requires strict `JSON` schema compliance. Always pair sampling or effort controls with `output_config={"format": ...}` and code-level validation.

#### Adaptive Thinking, Effort, and Fast Mode (`4.7+` / `5.x`)
Older Claude models (`4.5`, `4.6`) accepted a manual `thinking={"type": "enabled", "budget_tokens": N}` parameter. On modern Claude models (`claude-fable-5-2`, `claude-opus-5-5`, `claude-sonnet-5-5`, `claude-haiku-5-5`, `4.7`, and `4.8`), **both manual `budget_tokens` and `thinking={"type": "disabled"}` (on `Opus 5.5` / `Sonnet 5.5`) are rejected with HTTP `400`**—lower `output_config.effort` to reduce thinking rather than disabling it or prompting *"think less"*.

Instead, enable **`thinking={"type": "adaptive"}`** and steer reasoning depth with **`output_config={"effort": "low" | "medium" | "high" | "xhigh" | "max"}`**:
- **Mechanism & defaults:** Claude dynamically decides whether and how much to think based on prompt complexity, capped by your `effort` setting. Notably, **`claude-sonnet-5-5` defaults to `"high"` effort** (a frequent driver of unexpected thinking-token spend), whereas `opus-5-5` and `haiku-5-5` default to `"medium"`. Inspect `usage.output_tokens_details.thinking_tokens` to isolate thinking spend from visible text.
- **Fast Mode (`speed: "fast"`):** Available on **`Opus 5.5`** (not `Sonnet` or `Haiku`) at premium pricing, `speed: "fast"` accelerates output generation by up to **2.5x** tokens/sec without changing intelligence or `TTFT`.
- **Trade-offs:** `"low"` minimizes TTFT and output token spend for classification or routing; `"high"`, `"xhigh"`, or `"max"` improves multi-step code synthesis and edge-case debugging at the cost of higher latency and thinking-token billing.
- **Tool-choice constraint (`HTTP 400`):** When thinking is enabled, only `tool_choice="auto"` or `tool_choice="none"` is valid—forcing a tool with `tool_choice="any"` or `{"type": "tool", ...}` returns **HTTP `400`** (see [Domain 8: Tools and MCP](./D8-Tools-and-MCP.md) for `tool_choice` modes).

**Key generation parameters:**

- **`thinking`:** Enables adaptive reasoning tokens and requires `{"type": "adaptive"}`, because passing a manual `budget_tokens` value returns `HTTP 400` on `4.7+` and `5.x` models.
- **`output_config.effort`:** Caps reasoning depth and token latency using `"low"`, `"medium"`, `"high"`, `"xhigh"`, or `"max"`.
- **`count_tokens()`:** Runs a zero-inference pre-flight input token check via `client.messages.count_tokens(model=..., system=..., messages=...)`, returning `input_tokens` before billing.
- **`temperature` / `top_p` / `top_k`:** Serve as legacy sampling controls for `4.5` and `4.6` non-thinking modes only, and are rejected with `HTTP 400` on `4.7+`/`5.x` models or whenever thinking is enabled.

```python
# INVALID on 4.7+ / 5.x: legacy budget_tokens and temperature=0.0 both return HTTP 400
# bad = client.messages.create(model="claude-sonnet-5-5", max_tokens=4096, temperature=0.0, thinking={"type": "enabled", "budget_tokens": 2048}, messages=messages)

# VALID: pre-flight token count + adaptive thinking with effort control (no temperature on 5.x)
token_count = client.messages.count_tokens(
    model="claude-sonnet-5-5",
    messages=messages,  # Zero-inference check to verify context limits and cache floors before billing
).input_tokens
response = client.messages.create(
    model="claude-sonnet-5-5",
    max_tokens=4096,  # Hard cap shared by internal thinking tokens and visible output text
    thinking={"type": "adaptive"},  # Required on 4.7+ / 5.x; manual budget_tokens is rejected
    output_config={"effort": "low"},  # Bounds reasoning depth to keep TTFT and output spend low
    messages=messages,
)
```

**Why valid is better:** `4.7+` and `5.x` models reject manual `budget_tokens` and `temperature` with `HTTP 400`; using `thinking={"type": "adaptive"}` with `output_config={"effort": "low"}` avoids request errors and keeps thinking-token output costs bounded.
- **Cache interaction:** Changing `output_config.effort` between turns alters prefix framing and invalidates downstream cached blocks, so pin `output_config.effort` to a constant value across cached turns.

#### `max_tokens` & Thinking-Token Billing
`max_tokens` sets the hard upper bound on generated tokens for a single response, up to the model's **`128K`** maximum output cap (note that `128K` output capacity is distinct from the `200K`/`1M` total context window). Two billing and budgeting rules trip up developers most often:
- **Thinking tokens bill as output tokens (`display="summarized"` vs. omitted):** Internal thinking tokens bill at the **output token rate** (`~3x–5x` input rate) and share the single `max_tokens` cap (`128K` max output) together with visible response text. When thinking display is omitted (default on configurations that hide reasoning text), `thinking` blocks carry no readable summary text, yet every internal reasoning token is still billed at the output rate and still consumes `max_tokens` headroom. A too-tight `max_tokens` can trigger `stop_reason="max_tokens"` before any `text` block emits, so set `thinking={"type": "adaptive", "display": "summarized"}` when debugging reasoning traces without altering output billing.
- **Zero-cost pre-flight budgeting with `client.messages.count_tokens()`:** Before dispatching large or variable-length prompts, call `client.messages.count_tokens()` at **zero inference cost** (no token billing) to measure exact input token counts ahead of execution. This lets you catch whether a `claude-haiku-5-5` prompt would cross the `> 100K` `5x` price cliff, verify that a static prefix meets the model's minimum cache floor (`512`, `1,024`, `2,048`, or `4,096` tokens), and reserve enough headroom under `max_tokens` and context limits.
- **Post-Blueprint `5.6` Delta (Dec 2026):** While `CCDV-F v1.1` tests `5.5` models as its baseline, **`claude-sonnet-5-6`** enables adaptive thinking by default (so pinning `output_config.effort` and sizing `max_tokens` matter even when `thinking` is omitted), and the **`thinking-display-titles-2026-12-01`** beta header streams compact thinking titles instead of full reasoning summaries for lightweight trace visibility.

*References: [Models Overview](https://platform.claude.com/docs/en/models/overview) · [Adaptive Thinking & Effort](https://platform.claude.com/docs/en/build-with-claude/thinking)*

> **Exam Perspective:** On `4.7+` and `5.x` models, never pass `temperature` or `thinking={"type": "enabled", "budget_tokens": ...}` (both trigger `HTTP 400`). Remember that thinking tokens bill at the **output** rate, and toggling `output_config.effort` mid-session invalidates prompt caches.

---

### 4.2 Model Tier Selection and Release Planning

#### Why Workload-to-Tier Matching Beats Defaulting to the Largest Model
Model tier selection matches a workload's accuracy, latency, and budget constraints to the right Claude family (`Haiku`, `Sonnet`, `Opus`, or `Fable`), while release planning ensures model upgrades and deprecations never break production behavior silently.

```mermaid
---
config:
  fontFamily: "Arial, sans-serif"
  flowchart:
    padding: 16
---
flowchart TD
    TASK["Incoming Workload"] --> Q1{"High-volume routing,\nclassification, or low\nlatency UI?"}
    Q1 -->|Yes| Q2{"Is total prompt\n<= 100K tokens?"}
    Q2 -->|Yes| HAIKU["Use claude-haiku-5-5\n(Fast, Lowest Cost)"]
    Q2 -->|No| SONNET["Use claude-sonnet-5-5\n(Avoid >100K Price Cliff)"]
    Q1 -->|No| Q3{"Complex multi-step\nsynthesis or edge cases?"}
    Q3 -->|Yes| OPUS["Use claude-opus-5-5\n(Highest Reasoning)"]
    Q3 -->|No| SONNET
```

#### Tier Comparison and Operational Watchouts

| Model Tier | Best-Fit Workloads | When NOT to Use | Key Pricing / Operational Watchout |
|---|---|---|---|
| **`claude-haiku-5-5`** | Use for high-throughput classification, routing, extraction, and low-latency User Interfaces (`UIs`). | Avoid for prompts exceeding `100K` tokens or deep multi-hop architecture synthesis. | It hits a **`5x` input price cliff above `100K` tokens**, and its cache read multiplier is `0.1x`. |
| **`claude-sonnet-5-5`** | Use as the balanced default for coding, tool-using agents, and production Retrieval-Augmented Generation (`RAG`). | Avoid for ultra-simple routing where Haiku (`<=100K`) already meets accuracy at lower cost. | It offers the best cost-to-quality ratio for general agent loops with a **`0.05x`** cache read multiplier. |
| **`claude-opus-5-5`** | Use for complex multi-step reasoning, architecture synthesis, and hard edge cases. | Avoid for high-volume classification where latency and per-token cost dominate. | It carries higher per-token cost and latency, so test `effort="medium"` or `"high"` before `"max"`. |
| **`claude-fable-5-2`** | Use as the flagship frontier model for demanding reasoning, coding, science, finance, and long-horizon agentic tasks (`1M` context, `128,000` (`128K`) max output shared across thinking and text tokens, with adaptive thinking always on and defaulting to `"high"` effort). | Avoid for ultra-simple, latency-sensitive routing where Haiku 5.5 (`<=100K`) meets accuracy at a fraction of Fable 5.2's cost (`$8.00 / $40.00` per million tokens (`MTok`)). | It shares the `512`-token minimum cache floor with `5.5` models and uses a **`0.025x`** cache read multiplier (`$0.20 / $8.00`). |

#### Release Planning, Lifecycle Stages, and Deprecations
Anthropic manages every released model snapshot through **four lifecycle stages**:
1. **`Active`:** An active model is the current, recommended production release with full engineering support.
2. **`Legacy`:** A legacy model has been superseded by a newer release, so it remains callable for existing workloads but is no longer recommended for new deployments.
3. **`Deprecated`:** A deprecated model is scheduled for shutdown and carries at least a **60-day deprecation notice** before removal.
4. **`Retired`:** A retired model is permanently shut down, meaning any API request targeting its model ID fails with **`404 not_found_error`**.

- **All Claude model IDs are pinned snapshots:** Unlike floating `-latest` aliases, every released Claude model ID—including undated names such as `claude-sonnet-5-5`—points to a fixed weight snapshot in production. Pin exact snapshot IDs in `staging` and `prod` rather than floating aliases so tool calling, formatting, and refusal boundaries never shift unexpectedly.
- **Data residency (`inference_geo: "us"`):** When US-only inference is required on the first-party Claude API, set `inference_geo="us"` (supported on **`4.6+`**, returns **`HTTP 400`** on earlier models such as `Haiku 4.5`, and bills **`1.1x`**; on Amazon Bedrock, residency is governed by endpoint/inference profile rather than `inference_geo`).
- **Testing & justification strategies:** Use **Efficiency-first** (start on Haiku, upgrade only on a measured eval gap) or **Capability-first** (start on Opus, step down or lower effort; escalate to `Fable` if highest effort fails). Compare **cost per completed task including failed retries** specifically on the **hardest 10%** of tasks, and roll out model upgrades using **shadow traffic** and **one-workload-at-a-time cutovers**.
- **Track retirement dates and cloud-provider schedules:** For example, on Anthropic's first-party API, **`claude-sonnet-4-5-20250929` retired on `2026-11-30`**, and **`claude-opus-4-5-20251101` is deprecated and retires on `2027-01-22`**. Note that **Amazon Bedrock and Google Cloud Vertex AI** maintain independent lifecycle and retirement schedules for hosted Claude models, so always verify dates against your active deployment platform.
- **Regression-gated model cutover:** Before switching a production service to a newer model (such as `opus-4-5` to `opus-5-5` or `sonnet-5-5`), run your **golden-set regression evals with per-slice breakdowns** (such as language, document type, or multi-hop complexity cohorts—never aggregate pass rate alone, which can mask cohort regressions under Simpson's Paradox) (see [Domain 4: Eval, Testing, and Debugging](./D4-Eval-Testing-and-Debugging.md)). Verify accuracy, structured output adherence (`output_config.format` and `5.6` `schema_enforcement_failed`), tool-trigger rate, and latency Service Level Agreements (`SLAs`), replace `budget_tokens` with `adaptive` thinking, and remove any `temperature`, `top_p`, or `top_k`. When a `Retired` model fails with `HTTP 404 not_found_error`, never retry `404` or swap blindly onto `-latest` in production—pin an active dated replacement, clean incompatible parameters, and gate cutover on golden + slice evals.
- **Re-evaluating parameter upgrades (`effort` vs. latency and cost):** Whenever changing a parameter such as `output_config.effort`, `thinking`, `clear_thinking_20251015` `keep`, or prompt wording, change one variable at a time and re-run the golden eval set + cache-hit checks. When tuning reasoning depth, **step `output_config.effort` upward (`low` -> `medium` -> `high`) on your golden eval set**. Stop at the lowest setting that meets your accuracy bar and keeps 95th-percentile (`p95`) latency within your SLA. Do not default to `"max"` or a higher-cost tier.

*References: [Models Overview](https://platform.claude.com/docs/en/models/overview) · [Model Deprecations](https://platform.claude.com/docs/en/about-claude/models/model-deprecations) · [Pricing & Tier Cliffs](https://platform.claude.com/docs/en/models-and-pricing/pricing)*

---

### 4.3 Cost Diagnosis and Layered Prompt Caching

#### How Prompt Caching Works
Prompt caching hashes an **exact byte-for-byte prefix** in the fixed order **`Tools -> System -> Messages`** up to each `cache_control` breakpoint:
- **⏱️ TTL window:** The cache retains matched prefixes for a **5-minute** Time-To-Live (`TTL`) by default, or an optional **1-hour** `TTL` when traffic is sparse.
- **⚡ Compute skipped:** On a cache hit, Claude reuses the stored Key-Value (`KV`) state instead of recomputing prefill attention over the static prefix, which lowers Time To First Token (`TTFT`).
- **💰 Cached input rate:** Cache reads are billed at **`0.025x`** on `claude-fable-5-2`, **`0.05x`** on `claude-sonnet-5-5` and `claude-opus-5-5`, and **`0.1x`** on `claude-haiku-5-5` and `4.x` models.

```mermaid
---
config:
  fontFamily: "Arial, sans-serif"
  flowchart:
    padding: 16
---
flowchart TD
    T["1. Tools (Static)"] --> S["2. System Prompt (Static)\n+ Breakpoint 1"]
    S --> M1["3. Shared Policy / Few-Shot\n(Periodic) + Breakpoint 2"]
    M1 --> M2["4. User Query\n(Per-Request - NO Breakpoint)"]
```

#### Exact Minimum Cacheable Token Floors and Multipliers (`v1.1` Reference)
Cumulative tokens from the start of the request up to a breakpoint must meet the model's minimum floor. If they fall below that floor, **caching silently does not activate**. You pay `1.0x` input with zero cache writes or hits.

| Model Family | Minimum Prefix Floor | Cache Read Multiplier | Cache Write Multiplier |
|---|---:|---|---|
| `claude-fable-5-2`, `opus-5-5`, `sonnet-5-5`, `haiku-5-5` | **`512` tokens** | `0.025x` (Fable 5.2) / `0.05x` (Sonnet/Opus 5.5) / `0.1x` (Haiku 5.5) | `1.25x` (5-min TTL) / `2.0x` (1-hr TTL) |
| `claude-sonnet-4-6`, `sonnet-4-8`, `sonnet-5` | **`1,024` tokens** | `0.1x` | `1.25x` (5-min TTL) / `2.0x` (1-hr TTL) |
| `claude-opus-4-7` | **`2,048` tokens** | `0.1x` | `1.25x` (5-min TTL) / `2.0x` (1-hr TTL) |
| `claude-opus-4-5`, `opus-4-6`, `haiku-4-5` | **`4,096` tokens** | `0.1x` | `1.25x` (5-min TTL) / `2.0x` (1-hr TTL) |

#### Cache-Aware Rate Limits and Parameter Invalidation
- **Cache-aware Input Tokens Per Minute (`ITPM`):** On Anthropic's API, cached read tokens (`cache_read_input_tokens`) do **not** count against your `ITPM` rate limit on `4.x`/`5.x` models—only uncached input tokens and `cache_creation_input_tokens` count. That means fixing a broken cache both cuts spend and unlocks higher throughput.
- **Parameter-driven cache invalidation:** Changing `output_config.effort`, toggling `citations` on or off, or switching `tool_choice` mid-session alters internal prefix framing and invalidates downstream cached blocks. Pin `output_config.effort` and keep those settings constant across cached turns rather than toggling them per turn.

#### Single vs. Layered vs. Rolling Breakpoints (and Automatic Caching)
- **Single Breakpoint:** Place one `cache_control` at the end of your static `Tools + System` block when user turns are short and single-turn.
- **Layered Breakpoints:** Place Breakpoint 1 after `Tools + System` (changes rarely) and Breakpoint 2 after shared policy docs or few-shot examples (changes hourly/daily). Even if the policy doc updates, `Tools + System` remains a cache hit.
- **Rolling Multi-Turn Breakpoint:** In a 20-turn conversation, a static breakpoint after `System` alone still re-bills turns 1–19 at full `1.0x` input cost on turn 20 (quadratic cost growth). Advancing a single rolling `cache_control` breakpoint onto the latest stable turn keeps all prior turns warm at `0.05x`–`0.1x` while only the newest user message pays full price—always strip the previous turn's marker first so you do not exceed the 4-breakpoint `HTTP 400` cap on turn 5:

```python
def advance_rolling_breakpoint(messages: list[dict]) -> list[dict]:
    """Strip prior message cache_control markers and pin one on the latest stable turn."""
    for msg in messages:
        if isinstance(msg.get("content"), list):
            for block in msg["content"]:
                block.pop("cache_control", None)
    if messages and isinstance(messages[-1].get("content"), list) and messages[-1]["content"]:
        messages[-1]["content"][-1]["cache_control"] = {"type": "ephemeral"}
    return messages
```
- **Top-Level Automatic Caching & 20-Block Lookback Limit:** You can pass a top-level `cache_control={"type": "ephemeral"}` parameter on the request instead of moving block markers manually. Anthropic's API then automatically places and advances the cache breakpoint on the last cacheable block in multi-turn conversations (defaulting to `ttl: "5m"` unless specified).
  - **Two critical caching traps:** First, using *only* top-level automatic caching caches turns within one conversation, but it never writes a breakpoint at the end of `system`, so Turn 1 of every new conversation pays a cold write on the shared prefix. Second, prompt caching **looks back at most 20 block positions**, so adding more than 20 blocks in one turn misses the prior cache entry unless you place an explicit breakpoint closer to that position. Keep explicit block-level `cache_control` breakpoints when you need deterministic layered separation between static `Tools` plus `System` and periodic policy documents.
- **Non-Increasing Cache TTL Ordering Rule (`HTTP 400` Trap):** When combining `1h` and `5m` cache lifetimes across prefix breakpoints, TTL values must appear in **non-increasing order from the start of the prefix to the end** (`1h` blocks must precede `5m` blocks in `Tools -> System -> Messages` order). Placing a `5m` block before a `1h` block—or mixing top-level automatic caching (`ttl: "5m"`) with an explicit block-level `"ttl": "1h"` breakpoint in conflicting order—fails request validation with **`HTTP 400`**.

```python
# INVALID: placing cache_control on the dynamic user message yields a 0% cache hit rate
# client.messages.create(..., messages=[{"role": "user", "content": [{"type": "text", "text": query, "cache_control": {"type": "ephemeral"}}]}])

# VALID: layer Tools -> System -> Messages breakpoints before dynamic user input
layered_cache_response = client.messages.create(
    model="claude-sonnet-5-5",
    max_tokens=512,
    tools=[*static_tools[:-1], {**static_tools[-1], "cache_control": {"type": "ephemeral"}}],  # Breakpoint 1
    system=[{"type": "text", "text": static_policy, "cache_control": {"type": "ephemeral"}}],  # Breakpoint 2
    messages=[{"role": "user", "content": dynamic_user_query}],  # Uncached per-request tail
)
```

**Why valid is better:** Prompt caching hashes byte-for-byte from `Tools -> System -> Messages`. Placing breakpoints after static `tools` and `system` blocks achieves high cache hit rates. In contrast, placing a breakpoint after the dynamic user query forces a `0%` cache hit rate on every unique request.

#### `5m` (`1.25x`) vs. `1h` (`2.0x`) TTL Break-Even Guidance
Choosing the default **5-minute (`5m`) TTL (`1.25x` write multiplier)** versus the **1-hour (`1h`) TTL (`2.0x` write multiplier)** depends on request cadence:
- **Use `5m` (`1.25x`)** for active, high-frequency traffic where requests arrive at least once every few minutes. Each cache hit refreshes the `5m` window. The lower `1.25x` write surcharge breaks even on the **first warm read (2nd request total)** (`1.25x + 0.10x = 1.35x < 2.00x`).
- **Use `1h` (`2.0x`)** when requests arrive at sparse intervals between 5 and 60 minutes apart (rule of thumb: if **~1 turn in 20** arrives after a `5m–1h` gap, `1h` wins; measure on `Sonnet 5.5` where `0.05x` reads make keeping `5m` warm competitive). Inspect `usage.cache_creation.ephemeral_5m_input_tokens` vs. `ephemeral_1h_input_tokens` to verify which TTL was written. Paying `2.0x` once per hour is cheaper than letting a `5m` cache expire and repeatedly paying `1.25x` cold writes (`2 * 1.25x = 2.5x` after only two expirations).
- **Quick steady-state sanity check:** Consider a `20,000`-token prefix receiving `1,000` steady requests per hour (never more than a few seconds apart). At `1.25x` write and `0.1x` read, `1` request writes at `1.25x` and `999` read at `0.1x`. The average prefix cost settles near `0.1x`, which is roughly a **`90%` cost reduction**.

#### Worked Numerical Cost-Optimization Trace (`claude-sonnet-5-5`, `1,760` Input Tokens/Request)
Suppose each request sends `350` static tool tokens, `450` static system tokens, `900` periodic policy-doc tokens, and `60` per-request user-query tokens. Assume `1,000` steady-state calls arrive within the 5-minute TTL (`1` cold write and `999` warm reads):

| Strategy | Breakpoint Placement | Cached Tokens Hit / Call | Effective Input Cost Units / Call (Steady State) | 1,000-Call Total (Including Cold Write) | Relative Spend |
|---|---|---:|---:|---:|---|
| **1. Misplaced Single Breakpoint** | Place after `user_question` (`per_request`). | `0` | `1,760 * 1.0 = 1,760.0` | `1,760,000` | `100%` (Baseline) |
| **2. Layered Breakpoints** | Place after `system` (`800` tokens) and after `policy` (`1,700` total). | `1,700` at `0.05x` | `(1,700 * 0.05) + 60 = 145.0` | `2,185 + (999 * 145) = 147,040` | **`8.4%`** (`91.6%` saved) |
| **3. Rolling Multi-Turn Breakpoint** | Advance the breakpoint onto the latest stable turn as history grows. | Prior turns stay cached at `0.05x`. | Only the newest turn pays `1.0x` or `1.25x`. | It eliminates `O(N^2)` history re-billing. | It prevents quadratic re-billing. |
| **4. Layered Cache + Batch API (`0.5x`)** | Submit the same layered breakpoints via the Message Batches API. | It caches `1,700` tokens at `0.05x` and applies the `50%` batch discount. | `145.0 * 0.5 = 72.5` | `~73,520` | **`4.2%`** (`95.8%` saved) |

Pair caching with explicit **token budgets** (`max_tokens` sized to expected output, **`task_budget` (beta)** for advisory agent-loop pacing while `max_tokens` remains the hard per-call limit, and `output_config={"effort": "low"}` for simple routing) so runaway verbosity never erodes input savings. **Exam trap:** Never lower `max_tokens` to save money—the model does not see `max_tokens`, truncates mid-sentence, still bills, and triggers user retries (ask for concise format in the prompt instead). Also remember that `count_tokens()` returns exact pre-execution raw input token counts (excluding runtime cache hit/write split and output tokens).

*References: [Prompt Caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) · [Pricing](https://platform.claude.com/docs/en/models-and-pricing/pricing)*

---

### 4.4 Cost Attribution and Latency Measurement

#### Cost Attribution by Tenant, Feature, and Workspace Key
In production multi-tenant systems, aggregate monthly bills hide which workflow or customer is driving spend. Attribute cost at the request level by logging `response.usage` counters (`input_tokens`, `output_tokens`, `cache_creation_input_tokens`, `cache_read_input_tokens`) alongside application metadata (`tenant_id`, `feature`, `model`, and `is_batch`), using the **Usage and Cost Analytics API (beta)** (requires an org-level **Admin API key**, ~4–24h lag vs. ~30m for legacy Usage/Cost), or by isolating environments and teams behind separate Anthropic **workspace API keys**. Always **re-rank cost drivers after each optimization** (once caching cuts system prompt spend, cache writes or nightly batch runs can become the new #1 driver).

When computing attributed United States Dollar (`USD`) spend per request, apply the exact multiplier for each token bucket rather than multiplying total input tokens by the base rate:
- **Uncached input:** Multiply `input_tokens` by `base_input_rate`, and verify whether `claude-haiku-5-5` crossed the `100K`-token `5x` price cliff.
- **Cache write:** Multiply `cache_creation_input_tokens` by `base_input_rate` and the write multiplier (`1.25` for a `5m` TTL or `2.0` for a `1h` TTL).
- **Cache read:** Multiply `cache_read_input_tokens` by `base_input_rate` and the tier's read multiplier (`0.025` on Fable `5.2`, `0.05` on Sonnet or Opus `5.5`, or `0.10` on Haiku `5.5` and `4.x` models).
- **Batch discount:** Multiply the entire request cost (input, cache, and output tokens combined) by `0.50` when the request runs through the Message Batches API.

#### 3-Step Cost Spike Diagnostic Workflow
When a tenant or feature bill spikes unexpectedly, inspect `response.usage` counters in this exact order to isolate the root cause:
1. **Check for uncached input (`input_tokens` vs. `cache_read_input_tokens`):** If `input_tokens` dominates and `cache_read_input_tokens` is `0` (or tiny), your cache is not activating. Verify `Tools -> System -> Messages` ordering and check that the prefix meets the model's minimum token floor. Also check whether `claude-haiku-5-5` crossed the `100K` `5x` price cliff.
2. **Check for cache-write churn (`cache_creation_input_tokens`):** If `cache_creation_input_tokens` stays high relative to `cache_read_input_tokens`, something is invalidating or expiring the prefix. Look for dynamic text before breakpoints or mid-session changes to `output_config.effort`, `citations`, or `tool_choice`. Also check whether a `5m` TTL is expiring on sparse traffic, and switch to `1h` TTL if so.
3. **Check for output and thinking bloat (`output_tokens`):** Output tokens (including adaptive thinking tokens) cost ~3x–5x input tokens. High `output_tokens` often dominates total spend even when input caching works. For example, consider an extraction endpoint averaging `1,200` input tokens and `2,800` output tokens (mostly thinking) at `5x` output pricing. Output accounts for `~92%` of its cost (`(2800 * 5) / (1200 + 2800 * 5) = 92.1%`). In that case, **lower `output_config.effort`** and return concise **structured output without prose explanations** (and do not recommend the asynchronous Batch API if a human is waiting interactively).

#### Latency Measurement: TTFT vs. Total Latency Benchmarking
Averages over a single non-streaming call conflate network overhead, prompt prefill time, and output generation length. Always benchmark two distinct metrics using streaming (`client.messages.stream`):
1. **Time To First Token (`TTFT`):** Elapsed time from request dispatch (`t0 = time.perf_counter()`) to the first `content_block_delta` event. `TTFT` reflects prompt size, cache hit vs. miss (cache hits skip KV prefill), and `output_config.effort` thinking overhead.
2. **Total End-to-End Latency:** Elapsed time from `t0` to `message_stop`. Total latency is dominated by `output_tokens` generated (including thinking tokens) and `max_tokens` bounds.

Run at least 20–30 warm requests per configuration. Report 50th-percentile (`p50`) and 95th-percentile (`p95`) latency separately for cache-miss cold calls versus cache-hit warm calls. That lets you verify whether switching from `"high"` to `"low"` effort or enabling layered caching meets your interactive SLA.

```python
import time

start_time = time.perf_counter()
ttft_seconds: float | None = None
with client.messages.stream(model="claude-sonnet-5-5", max_tokens=512, messages=messages) as stream:
    # Check raw content_block_delta events (stream.text_stream hides thinking latency)
    for event in stream:
        if ttft_seconds is None and event.type == "content_block_delta":
            ttft_seconds = time.perf_counter() - start_time
    final_message = stream.get_final_message()
ttft_display = f"{ttft_seconds:.3f}s" if ttft_seconds is not None else "none"
print(f"TTFT={ttft_display}, cache_read={final_message.usage.cache_read_input_tokens}")
```

> **Exam Perspective:** When a scenario describes a sudden cost spike, inspect `response.usage` in order: `input_tokens` (cache miss or Haiku `100K` cliff), `cache_creation_input_tokens` (prefix churn or short `5m` TTL), then `output_tokens` (high `effort` thinking bloat).

---

## 5. Progressive Worked Examples (Python 3.12+)

Having covered the core mechanics of thinking budgets, tier cliffs, and cache prefixes, let us put them into practice—starting with a minimal `claude-sonnet-5-5` classification call and scaling up to layered caching and `0.5x` batching.

### 5.1 Hello World: Adaptive Thinking and Effort Configuration

This minimal example configures `claude-sonnet-5-5` with adaptive thinking and low effort for a latency-sensitive classification call, avoiding the deprecated `budget_tokens` parameter.

```python
import anthropic


def classify_ticket(ticket_text: str) -> str:
    """Classify a support ticket using adaptive thinking at low effort."""
    client = anthropic.Anthropic()  # Reads ANTHROPIC_API_KEY from env
    response = client.messages.create(
        model="claude-sonnet-5-5",
        max_tokens=128,  # Tight cap keeps single-word classification fast and inexpensive
        thinking={"type": "adaptive"},  # Let Claude 5.5 skip deep reasoning when unnecessary
        output_config={"effort": "low"},  # Minimize TTFT and thinking-token billing for routing
        system="Classify the ticket as 'billing', 'technical', or 'other'. Reply with one word.",
        messages=[{"role": "user", "content": ticket_text}],
    )
    # Extract the first text block (adaptive thinking may emit a thinking block before text)
    for block in response.content:
        if block.type == "text":
            return block.text.strip()
    raise RuntimeError("No text block returned in response.")
```

✅ **Why this works & edge cases:**
- `thinking={"type": "adaptive"}` lets Claude `5.5` decide whether any internal thinking is needed, and `effort="low"` keeps TTFT low.
- Iterating over `response.content` and checking `block.type == "text"` is essential because adaptive thinking may emit a `thinking` block before the `text` block—blindly indexing `response.content[0].text` can fail.

### 5.2 Production Pattern: Validating Layered and Rolling Cache Breakpoints

Before deploying a prompt pipeline, validate breakpoint ordering and model token floors locally so you never ship a silent `0%` cache-hit bug. The repository's `cert_diagnostics.py` helper models this exact check:

```python
from cert_diagnostics import CacheBlock, validate_cache_breakpoints

blocks = [
    # Static prefix: tools (350) + system (450) = 800 tokens, exceeding Sonnet 5.5's 512-token floor
    CacheBlock("tools", "crm_tools", 350, "static", has_breakpoint=False),
    CacheBlock("system", "core_instructions", 450, "static", has_breakpoint=True),
    # Second breakpoint caches periodic policy separately so policy edits do not bust tools+system
    CacheBlock("messages", "customer_policy", 900, "periodic", has_breakpoint=True),
    # Per-request user input stays uncached at the tail of the prefix
    CacheBlock("messages", "user_question", 60, "per_request", has_breakpoint=False),
]
result = validate_cache_breakpoints(blocks, "claude-sonnet-5-5")
assert result.valid and result.effective_cached_tokens == 1700
```

After dispatching a layered-cache request (using the `Tools -> System -> Messages` pattern from [Section 4.3](#43-cost-diagnosis-and-layered-prompt-caching)), verify cache activation and hit rate from `response.usage`:

```python
def summarize_cache_usage(usage: dict[str, int | None]) -> dict[str, float | int]:
    """Compute total input tokens and cache hit rate from response.usage."""
    uncached = usage.get("input_tokens") or 0
    written = usage.get("cache_creation_input_tokens") or 0
    read = usage.get("cache_read_input_tokens") or 0
    total_input = uncached + written + read
    hit_rate = (read / total_input) if total_input else 0.0
    return {"total_input": total_input, "cache_write": written, "cache_read": read, "hit_rate": round(hit_rate, 3)}
```

#### Sample Cache Write vs. Cache Read `usage` Responses

Compare `response.usage` across Turn 1 (cold cache write) and Turn 2 (warm cache hit) for the exact same `Tools -> System -> Messages` prefix:

```json
// Turn 1 (Cache Write): cache_creation_input_tokens > 0, cache_read_input_tokens == 0
{
  "stop_reason": "end_turn",
  "usage": {
    "input_tokens": 60,
    "cache_creation_input_tokens": 1350,
    "cache_read_input_tokens": 0,
    "output_tokens": 88
  }
}

// Turn 2 (Cache Hit): cache_creation_input_tokens == 0, cache_read_input_tokens == 1350 (0.05x on Sonnet 5.5)
{
  "stop_reason": "end_turn",
  "usage": {
    "input_tokens": 64,
    "cache_creation_input_tokens": 0,
    "cache_read_input_tokens": 1350,
    "output_tokens": 79
  }
}
```

**What to check when parsing `usage`:** Sum `input_tokens`, `cache_creation_input_tokens`, and `cache_read_input_tokens` to find total prompt size. If both `cache_creation_input_tokens` and `cache_read_input_tokens` are `0`, check two things. Your prefix may be below the model's minimum token floor (`512` on `5.5`), or your breakpoint sits after changing user text.

⚠️ **Edge cases:**
- If `system` alone is under `512` tokens on `sonnet-5-5`, the first breakpoint will not activate unless `tools + system >= 512`. Combine `tools` and `system` or ensure the cumulative prefix before the first breakpoint meets the model's floor.
- For multi-turn chat, move the second `cache_control` marker onto the latest stable message block on each turn (maximum 4 `cache_control` breakpoints per request).

### 5.3 Batch Processing (`0.5x`) Stacked with Prompt Caching & TypeScript Parity

When a workload can tolerate asynchronous turnaround (for example, nightly document classification or bulk evaluation), submit requests via `client.messages.batches.create(...)` for a **`50%` (`0.5x`) discount** on all input, cache, and output tokens (see [Domain 2: Applications and Integration](./D2-Applications-and-Integration.md) for general Batch API operational limits such as `100K` requests / `256 MB`, 24-hour SLA, 29-day retention, and no Zero Data Retention (`ZDR`)). Including `cache_control={"type": "ephemeral"}` on the shared `system` prefix stacks prompt caching (`0.05x`–`0.1x` reads) with the `0.5x` batch discount, while `custom_id` supports per-tenant cost attribution in the downloaded JavaScript Object Notation Lines (`JSONL`) output:

```python
import anthropic


def submit_cached_batch(policy_text: str, tickets: list[dict[str, str]]) -> str:
    """Submit a Message Batch stacking 0.5x batch pricing with prompt caching."""
    client = anthropic.Anthropic()
    requests = [
        {
            "custom_id": f"{item['tenant_id']}::{item['ticket_id']}",  # Attribution key in JSONL output
            "params": {
                "model": "claude-sonnet-5-5",
                "max_tokens": 256,
                "thinking": {"type": "adaptive"},
                "output_config": {"effort": "low"},
                "system": [{"type": "text", "text": f"Classify against policy:\n{policy_text}", "cache_control": {"type": "ephemeral"}}],
                "messages": [{"role": "user", "content": item["text"]}],
            },
        }
        for item in tickets
    ]
    return client.messages.batches.create(requests=requests).id
```

When polling `client.messages.batches.retrieve(batch_id)` until `processing_status == "ended"`, each line in the downloaded JSONL results file has a `custom_id` and a `result` envelope:

```json
{
  "custom_id": "tenant_a::ticket_101",
  "result": {
    "type": "succeeded",
    "message": {
      "stop_reason": "end_turn",
      "content": [{"type": "text", "text": "billing"}],
      "usage": {"input_tokens": 42, "cache_read_input_tokens": 1200, "output_tokens": 4}
    }
  }
}
```

Check `result.type == "succeeded"` (handling `"errored"`, `"canceled"`, or `"expired"` separately) and verify `message.stop_reason == "end_turn"` before attributing `message.usage` to `custom_id`.

<details>
<summary>TypeScript parity snippet (<code>@anthropic-ai/sdk</code>)</summary>

```typescript
import Anthropic from "@anthropic-ai/sdk";

const client = new Anthropic();
const batch = await client.messages.batches.create({
  requests: [
    {
      // Encode tenant and ticket IDs for per-tenant cost attribution in batch JSONL output
      custom_id: "tenant_a::ticket_101",
      params: {
        model: "claude-sonnet-5-5",
        max_tokens: 256,
        thinking: { type: "adaptive" }, // Required on 4.7+ / 5.x instead of manual budget_tokens
        output_config: { effort: "low" }, // Bound thinking tokens for high-volume batch triage
        // Ephemeral cache breakpoint stacks prompt caching with the 0.5x Batch API discount
        system: [{ type: "text", text: policyText, cache_control: { type: "ephemeral" } }],
        messages: [{ role: "user", content: ticketText }],
      },
    },
  ],
});
```

</details>

---

## 6. Decision Frameworks & Constraint-Flip Scenarios

When an exam question asks you to pick a model tier or cut API spend, identify the **binding constraint** first. Look for limits such as a 3-second Service Level Agreement (`SLA`) or a `100K`-token prompt length before choosing an optimization.

### 6.1 Quick Selection Matrix

| Scenario Requirement | Primary Choice | Why |
|---|---|---|
| You need synchronous simple routing or extraction on prompts under `100K` tokens. | Use `claude-haiku-5-5` with `output_config.effort` set to `"low"`. | It delivers the lowest cost and TTFT while staying below the `100K` price cliff. |
| You need synchronous processing on prompts over `100K` tokens or a multi-step agent loop. | Use `claude-sonnet-5-5` with layered prompt caching. | It avoids Haiku's `5x` `>100K` cliff and provides a `0.05x` cache read multiplier. |
| You are running offline bulk processing where a 24-hour turnaround window is acceptable. | Use the Message Batches API (`0.5x`) combined with layered prompt caching. | It stacks the `50%` batch discount on top of `90%–95%` cache savings. |
| You need hard architecture synthesis or must resolve edge cases where Sonnet fails. | Use `claude-opus-5-5` with `output_config.effort` set to `"high"`. | It provides maximum reasoning depth while keeping `max_tokens` bounded. |

### 6.2 Constraint-Flip Scenarios: How Latency SLAs, Volume, or Model Retirements Flip the Choice

- **Flip 1 (Latency SLA vs. Cost):** An overnight batch summarization pipeline (`0.5x` Batch API) is promoted to a synchronous user-facing endpoint with a 3-second SLA.
  - 🎯 *Decision:* Drop the asynchronous Batch API immediately, and keep **layered prompt caching with `output_config={"effort": "low"}`** on `claude-haiku-5-5` (if `<=100K` tokens) or `claude-sonnet-5-5` (if `>100K` tokens).
- **Flip 2 (Model Retirement):** Your production service is pinned to `claude-opus-4-5-20251101` (retiring `2027-01-22`) or starts returning `HTTP 404 not_found_error` after retirement.
  - 🎯 *Decision:* Never retry `404` with backoff or swap blindly to an unpinned `-latest` alias in production. Select an active dated snapshot (`claude-opus-5-5` or `claude-sonnet-5-5`), migrate any `budget_tokens` / `temperature` / prefill config to `thinking={"type": "adaptive"}` + `output_config.effort`, run your **golden-set + per-slice regression evals** on staging/canary traffic, and verify that your prefix meets the `512`-token cache floor.
- **Flip 3 (Multi-Turn Growth):** A single-turn cached lookup evolves into a 20-turn coding assistant.
  - 🎯 *Decision:* Static `Tools + System` breakpoints alone will re-bill growing conversation history at `1.0x` on every turn. Add a **rolling breakpoint** on the latest stable turn (and pair with compaction or pruning if history approaches window limits).

### 6.3 Exam-Day Scenario-to-Action Triage

| Exam Scenario Clue | Exact `v1.1` Engineering Direction |
|---|---|
| Simple synchronous routing or extraction under `100K` tokens. | Use **`claude-haiku-5-5`** with `output_config.effort="low"`. |
| Synchronous prompt over `100K` tokens or multi-step agent loop. | Use **`claude-sonnet-5-5`** with layered prompt caching (avoids Haiku `5x` cliff). |
| Offline bulk job where a 24-hour turnaround is acceptable. | Combine **Message Batches API (`0.5x`)** with layered prompt caching. |
| Hard architecture synthesis or edge cases where Sonnet fails. | Escalate to **`claude-opus-5-5`** with `output_config.effort="high"`. |
| `1,500`-token static prompt shows `0` cache hits on `4.5` models. | Check the **cache floor** (`4,096` on `4.5` vs. `512` on `5.2`/`5.5`). |
| 20-turn chat shows quadratic input token growth despite static cache. | Add a **rolling cache breakpoint** on the latest stable turn. |
| Model is pinned to a retiring `4.5` ID (`2027-01-22`) or hits `404 not_found_error`. | Never retry `404`; clean `budget_tokens`/`temperature`, run **golden + slice regression evals**, and cut over to an active dated snapshot. |
| Changing `output_config.effort`, `thinking`, or `keep` parameters. | Change one variable at a time, re-run **golden + slice evals**, and check cache reads (`Tools -> System -> Messages`) and `p95` latency. |

---

## 7. Failure Modes & Troubleshooting

Once your implementation moves into testing and production, most Domain 5 debugging questions involve either a `400` error after a model upgrade or a prompt cache that silently reports zero hits. Use the troubleshooting guide below to trace each symptom to its exact cause.

- **HTTP `400` after upgrading to `4.7+`/`5.x` or enabling thinking:**
  - **Likely cause:** The request still passes legacy `thinking.budget_tokens` or sampling parameters (`temperature`, `top_p`, `top_k`).
  - **Evidence to inspect:** Review the request payload and the `400` error message.
  - **Correct diagnosis:** Both manual `budget_tokens` and sampling parameters are rejected on `4.7+`/`5.x` models and in thinking modes ([Section 4.1](#41-generation-mechanics-and-model-options)).
  - **Recommended fix:** Switch to `thinking={"type": "adaptive"}` with `output_config.effort`, drop sampling parameters, and use `output_config.format` for structured output.
  - **Exam trap:** Engineers often carry `4.5` or `4.6` request configurations forward unchanged into `4.7+` or `5.x` deployments.
- **`cache_read_input_tokens` stays `0` despite `cache_control`:**
  - **Likely cause:** The prefix falls below the model's minimum token floor (`512`, `1,024`, `2,048`, or `4,096`), or the breakpoint is placed after per-request user text.
  - **Evidence to inspect:** Check `usage.cache_creation_input_tokens`, `usage.cache_read_input_tokens`, and the token count before the breakpoint.
  - **Correct diagnosis:** The prefix either fails the minimum token floor or changes bytes on every call.
  - **Recommended fix:** Reorder blocks as `Tools -> System -> Messages`, move the breakpoint before dynamic user text, and ensure the prefix meets the model's minimum floor.
  - **Exam trap:** Developers sometimes place `cache_control` at the end of `messages` where unique user text invalidates the prefix.
- **Sudden `5x` bill jump on `claude-haiku-5-5`:**
  - **Likely cause:** The prompt length crossed `100K` input tokens.
  - **Evidence to inspect:** Check `usage.input_tokens` per request.
  - **Correct diagnosis:** `claude-haiku-5-5` hits a `5x` pricing cliff once input exceeds `100K` tokens.
  - **Recommended fix:** Prune or retrieve context to stay under `100K` tokens, or switch to `claude-sonnet-5-5`.
  - **Exam trap:** It is a mistake to assume Haiku is always cheaper than Sonnet at any prompt length.
- **Cache invalidates mid-conversation:**
  - **Likely cause:** The application toggles `output_config.effort`, `citations`, or `tool_choice` between turns.
  - **Evidence to inspect:** Compare request diffs across turns alongside `cache_creation_input_tokens` spikes.
  - **Correct diagnosis:** Changing those parameters alters internal prefix framing and invalidates downstream cached blocks.
  - **Recommended fix:** Keep `output_config.effort`, `citations`, and `tool_choice` constant across cached turns.
  - **Exam trap:** Teams often blame the 5-minute TTL when request parameters actually changed mid-session.
- **Output varies slightly at `temperature=0` (non-thinking `4.5`/`4.6`):**
  - **Likely cause:** GPU floating-point non-associativity or Mixture-of-Experts (`MoE`) and dynamic batching tie-breakers shift near-tie token probabilities.
  - **Evidence to inspect:** Compare repeated runs that use identical request payloads.
  - **Correct diagnosis:** Even `temperature=0` is not bitwise-deterministic across parallel GPU executions.
  - **Recommended fix:** Add `output_config={"format": ...}` and code-level schema validation instead of relying on sampling settings.
  - **Exam trap:** Candidates sometimes assume `temperature=0` guarantees identical output strings on every run.
- **HTTP `400` or unexpected output truncation despite a `200K`/`1M` window:**
  - **Likely cause:** The request sets `max_tokens` above the model's `128K` maximum output limit.
  - **Evidence to inspect:** Compare the requested `max_tokens` value against the model's output cap.
  - **Correct diagnosis:** The configuration confuses total context window capacity (`200K` or `1M` input plus output) with the `128K` maximum output cap.
  - **Recommended fix:** Keep `max_tokens <= 128_000` and size it to the actual expected output.
  - **Exam trap:** Engineers sometimes assume a `1M` context window allows `500K`-token single responses.
- **High spend and missed latency SLA on simple tasks:**
  - **Likely cause:** The service defaults to `claude-opus-5-5` based on general benchmark reputation.
  - **Evidence to inspect:** Compare golden evaluation scores against Time to First Token (`TTFT`) and cost per `1,000` calls across model tiers.
  - **Correct diagnosis:** The team selected a model by benchmark reputation rather than workload fit.
  - **Recommended fix:** Benchmark `claude-haiku-5-5` (`<=100K` tokens) or `claude-sonnet-5-5` on your golden dataset first.
  - **Exam trap:** Teams often pick the flagship model when a faster, cheaper tier passes the same evaluation.
- **Token bill spikes after fixing `stop_reason="max_tokens"` (or with empty thinking blocks):**
  - **Likely cause:** The developer raised `max_tokens` blindly without inspecting token usage, or assumed omitted thinking display produces zero thinking tokens.
  - **Evidence to inspect:** Inspect `usage.output_tokens`, `output_config.effort`, and prompt verbosity, and remember that omitted thinking display still bills all reasoning tokens at output rates alongside visible text inside `max_tokens`.
  - **Correct diagnosis:** Increasing `max_tokens` masked why the model rambled or over-thought instead of fixing the root cause.
  - **Recommended fix:** Inspect `usage` logs, set `thinking={"type": "adaptive", "display": "summarized"}` during debugging, lower `output_config.effort`, or enforce concise `output_config.format` schemas.
  - **Exam trap:** Developers often treat `max_tokens` as a free fix or assume omitted thinking blocks are unbilled.
- **HTTP `400` when mixing `5m` and `1h` cache breakpoints (or automatic caching):**
  - **Likely cause:** A `5m` breakpoint (or top-level automatic caching defaulting to `ttl: "5m"`) appears before—or conflicts with—an explicit `"ttl": "1h"` breakpoint along the `Tools -> System -> Messages` prefix.
  - **Evidence to inspect:** Inspect all `cache_control` `ttl` values from `tools` through `system` to `messages`, plus any top-level `cache_control` field.
  - **Correct diagnosis:** Cache TTLs violated the **non-increasing ordering rule** (`1h` blocks must precede `5m` blocks from prefix start to end).
  - **Recommended fix:** Place `"ttl": "1h"` on earlier static blocks and `"ttl": "5m"` only on later shorter-lived blocks, or standardize on one TTL without mixing automatic `5m` caching and explicit `1h` blocks in conflicting order.
  - **Exam trap:** Engineers assume each breakpoint's TTL is independent rather than constrained to non-increasing prefix order.

---

## 8. What Candidates Commonly Confuse

Even after mastering individual API flags, exam scenarios often pair two similar-sounding controls or caching mechanisms as distractors. Below are the two Domain 5-specific caching distinctions; see [Exam Distractors & Look-Alikes (Domain 5)](../Cheat-Sheets/Exam-Distractors-and-Lookalikes.md#domain-5-model-selection--optimization-12) for the full comparison table (including `budget_tokens` vs. `effort`, `temperature` vs. `effort`/`format`, and Batch vs. Caching).

| Concept A | Concept B | Difference | How to identify in a scenario | Memory aid |
|---|---|---|---|---|
| **Static Breakpoint** | **Rolling Breakpoint** | A static breakpoint caches `Tools + System` once, whereas a rolling breakpoint advances onto the latest stable turn in multi-turn chat. | The scenario describes a 20-turn session whose input cost grows quadratically. | Use static breakpoints for single-turn prompts, and add a rolling breakpoint for multi-turn conversations. |
| **`512` Cache Floor** | **`4,096` Cache Floor** | The `512` floor applies to `5.2` and `5.5` models, whereas `4,096` applies to `opus-4-5`, `opus-4-6`, and `haiku-4-5` (`1,024` applies to `sonnet-4-6`, `sonnet-4-8`, and `sonnet-5`; `2,048` applies to `opus-4-7`). | The scenario gives an exact model ID and a `1,500`-token static prompt with `0` cache hits. | Remember the four cache floors: `512` for `5.5`, `1,024` for Sonnet `4.6`/`5`, `2,048` for Opus `4.7`, and `4,096` for `4.5`. |

### 8.1 4-Step MCQ Decision Process

1. **Identify the binding constraint:** Check for latency `SLA` (`< 5s` vs. `24h` batch), prompt length (`<= 100K` vs. `> 100K`), or accuracy floor.
2. **Isolate the dominant cost driver:** Inspect whether uncached static prefixes, growing multi-turn history, excessive thinking effort, or oversized tier selection drives spend.
3. **Select the targeted optimization:** Apply layered/rolling cache breakpoints, `output_config.effort`, Message Batches (`0.5x`), or tier routing (`Haiku`/`Sonnet`/`Opus`).
4. **Verify release and cache invariants:** Confirm the prefix meets the model's exact token floor (`512`, `1,024`, `2,048`, or `4,096`) via zero-cost `client.messages.count_tokens()`, verify non-increasing cache TTL order (`1h` before `5m`), keep `output_config.effort` pinned across cached turns, and gate any model upgrade with golden regression evals.

### 8.2 Common Mistakes That Cost Marks

1. **Batch API is not for synchronous `SLA`s:** Never pick Message Batches when a user-facing endpoint requires sub-5-second responses.
2. **Cache breakpoints fail silently below the model's token floor:** A `1,500`-token prefix caches on `5.5` (`512` floor) but misses completely on `haiku-4-5` (`4,096` floor).
3. **Static breakpoints do not cache growing chat turns:** Multi-turn sessions need a rolling breakpoint on the latest stable turn.
4. **Deprecated `thinking.budget_tokens` should be migrated:** On `4.7+` and `5.x`, use `thinking={"type": "adaptive"}` paired with `output_config.effort` (`4.6` supported the adaptive transition while rejecting manual `budget_tokens` starts on `4.7+` and `5.x`).
5. **Never swap model tiers in production without regression evals:** Behavior shifts across releases must be measured against your golden evaluation suite first.

**Quick Exam-Trap Pairs (`✗` vs. `✓`):**
- ✗ Lowering `max_tokens` to save money. → ✓ Ask for concise output in the prompt and lower `output_config.effort` (`Sonnet 5.5` defaults to `"high"`).
- ✗ Sending `thinking={"type": "disabled"}` on `Opus 5.5` / `Sonnet 5.5`. → ✓ Lower `output_config.effort` (`"disabled"` returns `HTTP 400`).
- ✗ Relying only on top-level automatic caching for Turn-1 savings. → ✓ Place an explicit breakpoint after `Tools + System` (and stay within the `20`-block lookback limit).
- ✗ Reusing `4.5` token counts on `4.7+` / `5.x` models. → ✓ Re-measure with `count_tokens()` (`4.7+`/`5.x` tokenize ~30% denser).

### 8.3 Split-Pane Exam Drills (Bug-Hunt Code + Dense-Prose Option Diff)

Exam items in Domain 5 frequently test your ability to spot multiple interacting API, caching, and pricing defects inside a single request handler or distinguish four nearly identical multi-sentence FinOps proposals. Practice both skills below before moving to Active Recall.

#### Drill A — 25–35 Line Multi-Bug Cost & Cache Walkthrough

Read the 32-line Python escalation handler below as if it appeared in the left pane of an exam question. Identify every defect that causes an `HTTP 400` validation failure, a silent `0%` cache hit rate, prefix invalidation across turns, or a `5x` pricing cliff before opening the Answer Key.

```python
import anthropic


def handle_escalation_turn(
    client: anthropic.Anthropic,
    tools: list[dict],
    policy_doc: str,
    history: list[dict],
    user_query: str,
    turn_index: int,
    utc_timestamp: str,
    estimated_tokens: int,
):
    # Route large escalation payloads to Haiku 5.5 to minimize token spend
    model = "claude-haiku-5-5" if estimated_tokens > 100_000 else "claude-sonnet-5-5"
    effort = "high" if turn_index % 2 == 1 else "low"
    system_blocks = [
        {"type": "text", "text": f"Request time: {utc_timestamp}", "cache_control": {"type": "ephemeral", "ttl": "5m"}},
        {"type": "text", "text": policy_doc, "cache_control": {"type": "ephemeral", "ttl": "1h"}},
    ]
    cached_tools = [*tools[:-1], {**tools[-1], "cache_control": {"type": "ephemeral", "ttl": "5m"}}]
    messages = [*history, {"role": "user", "content": user_query}]
    return client.messages.create(
        model=model,
        max_tokens=2048,
        temperature=0.0,
        thinking={"type": "enabled", "budget_tokens": 1024},
        output_config={"effort": effort},
        tools=cached_tools,
        system=system_blocks,
        messages=messages,
    )
```

<details>
<summary>Reveal Bug-Hunt Answer Key (5 Defects & Exact Fixes)</summary>

| Line(s) | Defect | Exact Mechanism & Impact | Required Fix |
|---|---|---|---|
| **Line 15** | Inverted tier routing (`claude-haiku-5-5` for `> 100K` payloads) without preflight check | Sending more than `100K` input tokens to `claude-haiku-5-5` triggers its **`5x` input price cliff**, and trusting `estimated_tokens` risks surprise cliff hits. | Call zero-cost `client.messages.count_tokens()` first; route `> 100K` payloads to `claude-sonnet-5-5` (or trim/retrieve under `100K`) and reserve `claude-haiku-5-5` for `<= 100K` routing/triage. |
| **Lines 16 & 28** | Toggling `output_config.effort` on alternating turns | Changing `output_config.effort` between turns alters internal prefix framing and invalidates downstream cached blocks on every turn. | Pin a single constant `output_config={"effort": "low"}` (or `"medium"` per golden evals) across all cached turns in the conversation. |
| **Line 18** | Dynamic `utc_timestamp` placed ahead of `policy_doc` in `system_blocks` | Prompt caching hashes byte-for-byte in `Tools -> System -> Messages` order; mutating `system_blocks[0]` on every call forces `0%` cache hits on `policy_doc` and `history`. | Keep `tools` and static `system` blocks invariant, and move `utc_timestamp` into the uncached dynamic user message at the tail of `messages`. |
| **Lines 18–19 & 21** | Placing `"ttl": "5m"` on `cached_tools` / `system_blocks[0]` before `"ttl": "1h"` on `system_blocks[1]` | Violates the **non-increasing cache TTL ordering rule** (`1h` blocks must precede `5m` blocks from prefix start to end), failing validation with **`HTTP 400`** (just like mixing top-level automatic `5m` caching with explicit `1h` blocks in conflicting order). | Put `"ttl": "1h"` on earlier static `tools` and `policy_doc` blocks (when traffic cadence justifies `2.0x` writes) and `"ttl": "5m"` only on later shorter-lived blocks (such as a rolling `history` breakpoint), or use `"5m"` throughout. |
| **Lines 26–27** | Passing `temperature=0.0` and manual `thinking={"type": "enabled", "budget_tokens": 1024}` on `5.x` | Sampling controls (`temperature`, `top_p`, `top_k`) and manual `budget_tokens` are both rejected with **`HTTP 400 invalid_request_error`** on `4.7+` and `5.x` models. | Remove `temperature=0.0` (use `output_config.format` plus code-level validation for structure) and set `thinking={"type": "adaptive"}` alongside pinned `output_config.effort`. |

*Bonus verification:* After applying all five fixes, confirm via `client.messages.count_tokens()` that `tools + policy_doc` meets the `512`-token minimum cache floor for `5.5` models, and place a rolling `cache_control` breakpoint on the latest stable turn in `history` so multi-turn costs stay linear rather than quadratic.

</details>

#### Drill B — Dense-Prose Option-Diff Elimination

**Scenario:** A FinOps audit flags a human-in-the-loop compliance review agent still pinned to **`claude-sonnet-4-5-20250929`** (retired on **`2026-11-30`** on Anthropic's first-party API, causing `404 not_found_error` on cutover attempts), configured with `temperature=0.0` and `thinking={"type": "enabled", "budget_tokens": 2048}`. Telemetry from `response.usage` shows each turn averages **`900` input tokens** (a `900`-token static `Tools -> System` prefix) and **`3,100` output tokens**—mostly hidden internal reasoning because thinking display is omitted—meaning output tokens billed at `5x` input pricing drive **`94.5%`** of total spend. An external verification tool takes **`6–9` minutes** between turns before returning results to a waiting analyst who expects an interactive response under `5` seconds once tool output arrives. Which remediation plan satisfies all operational, cost, and migration constraints?

- **A.** Migrate the service directly to `claude-haiku-5-5`, drop `temperature=0.0` and `budget_tokens` in favor of `thinking={"type": "adaptive"}` with `output_config={"effort": "low"}`, and submit turns through the Message Batches API (`0.5x`) to halve both input and output spend immediately. Enable top-level automatic caching (`cache_control={"type": "ephemeral"}`) with its default `5m` Time-To-Live (`TTL`) while keeping an explicit `"ttl": "1h"` block on the static `system` policy so long-lived instructions stay warm across `6–9` minute tool gaps. Because `claude-haiku-5-5` offers the lowest per-token rate, cut over traffic immediately after confirming the `900`-token static prefix exceeds Haiku's `512`-token floor via `client.messages.count_tokens()`.
- **B.** Gate the migration off `claude-sonnet-4-5-20250929` behind your golden regression evaluation suite by benchmarking `claude-sonnet-5-5` (evaluating `claude-haiku-5-5` only if accuracy holds), replacing `temperature=0.0` and manual `budget_tokens` with `thinking={"type": "adaptive"}` and a pinned `output_config={"effort": "low"}` constant across turns. Enforce concise `output_config.format` schemas (using `thinking={"type": "adaptive", "display": "summarized"}` during staging diagnostics to inspect reasoning bloat) while keeping `max_tokens` bounded to cut the dominant `3,100`-token output bill. Verify prefix lengths with zero-cost `client.messages.count_tokens()`, and place explicit `"ttl": "1h"` (`2.0x`) breakpoints on the static `Tools -> System` prefix ahead of any `"ttl": "5m"` rolling block so cached prefixes survive `6–9` minute tool gaps in valid non-increasing TTL order.
- **C.** Upgrade from `claude-sonnet-4-5-20250929` to `claude-sonnet-5-5` after running your golden regression evaluation suite, keeping `temperature=0.0` to preserve deterministic structured outputs and switching thinking to `thinking={"type": "adaptive"}` with `output_config={"effort": "high"}` so accuracy never drops. Because `3,100` output tokens risk hitting truncation, double `max_tokens` and add explicit `"ttl": "1h"` breakpoints on the `Tools -> System` prefix so cached reads at `0.05x` survive the `6–9` minute inter-turn tool latency. Verify with `client.messages.count_tokens()` that the `900`-token prefix meets the `512`-token floor, and rely on `1h` cache savings to cut total monthly spend by roughly `90%`.
- **D.** Upgrade immediately from `claude-sonnet-4-5-20250929` to `claude-sonnet-5-6` without running regression evaluations, omitting both `thinking` and `output_config.effort` on simple turns while setting `output_config={"effort": "max"}` on complex turns so thinking tokens are only billed when thinking display is `"summarized"`. Place a single explicit `"ttl": "5m"` (`1.25x`) cache breakpoint after the `900`-token `system` prefix to avoid the `2.0x` write surcharge of a `1h` cache, and enable `thinking-display-titles-2026-12-01` to eliminate hidden thinking-token billing. Preflight the static prefix with `client.messages.count_tokens()` and inspect `response.usage` after cutover to confirm cache hits across turns.

<details>
<summary>Reveal Mechanism-Diff Walkthrough & Option Rationales</summary>

| Option | Operative Mechanism & Cost Impact | Violated Binding Constraint |
|---|---|---|
| **A** | Submits turns via Message Batches (`0.5x`), mixes top-level automatic caching (`5m`) with explicit `1h` `system` block, and cuts straight to `claude-haiku-5-5`. | Breaks interactive `< 5s` analyst latency (`24h` Batch SLA), triggers **`HTTP 400`** by mixing automatic `5m` caching with explicit `1h` in conflicting order, and skips golden regression evals. |
| **B** | Gates `claude-sonnet-5-5` cutover on golden evals, removes `temperature`/`budget_tokens`, pins `effort="low"` plus concise `output_config.format`, and uses `1h` (`2.0x`) ahead of any `5m` block. | **None** — preserves synchronous latency, slashes the `94.5%` output cost driver, survives `6–9` minute tool latency with valid TTL order, and prevents `HTTP 400` or silent regressions. |
| **C** | Runs golden evals on `claude-sonnet-5-5`, retains `temperature=0.0`, sets `effort="high"`, doubles `max_tokens`, and adds `1h` caching assuming `~90%` total savings. | Triggers **`HTTP 400`** (`temperature=0.0` rejected on `5.x`), worsens the `94.5%` output bill via `effort="high"`, and mistakes `90%` input-prefix savings for total bill reduction. |
| **D** | Jumps unvalidated to `claude-sonnet-5-6`, omits `thinking`/`effort` on simple turns and toggles `effort="max"` on hard turns, uses `5m` (`1.25x`), and relies on `thinking-display-titles-2026-12-01`. | Triggers unbudgeted thinking on `sonnet-5-6` (adaptive thinking is on by default), misreads omitted/title display as unbilled, expires `5m` cache across `6–9` min gaps, busts cache via `effort` toggling, and skips evals. |

- **Correct Answer:** **`B`**
- **Domain & Main Topic:** `D5` — `Model Selection and Optimization` / `D5.1`–`D5.3` (`Generation Mechanics`, `Release Planning`, and `Cost Diagnosis`)
- **Why Correct:** Option **B** resolves all three binding constraints together. First, it retires `claude-sonnet-4-5-20250929` safely by gating `claude-sonnet-5-5` behind golden regression evaluations and migrating `temperature=0.0` and `budget_tokens` to `thinking={"type": "adaptive"}` plus pinned `output_config.effort`. Second, because `3,100` output tokens represent `94.5%` of spend, pinning `effort="low"`, tightening `output_config.format`, and bounding `max_tokens` (while inspecting `display="summarized"` in staging) cuts the dominant output driver without sacrificing synchronous latency. Third, placing explicit `"ttl": "1h"` (`2.0x`) ahead of any `"5m"` rolling block keeps the `900`-token static prefix (`>= 512` floor verified by zero-cost `count_tokens()`) warm across `6–9` minute tool gaps in valid non-increasing TTL order.
- **Why Other Options Are Incorrect:**
  - **A:** Message Batches (`0.5x`) is asynchronous (up to `24` hours) and cannot serve an interactive `< 5s` analyst workflow; combining top-level automatic `5m` caching with an explicit `"ttl": "1h"` block in conflicting order fails validation with **`HTTP 400`**; and swapping straight to `claude-haiku-5-5` without golden regression evals risks silent accuracy or schema drift.
  - **C:** Keeping `temperature=0.0` on `claude-sonnet-5-5` returns **`HTTP 400 invalid_request_error`**, raising `output_config.effort` to `"high"` and doubling `max_tokens` inflates the `94.5%` output cost driver, and caching a `900`-token input prefix cannot reduce total monthly spend by `90%` when input represents only `5.5%` of cost.
  - **D:** `claude-sonnet-5-6` enables adaptive thinking by default even when `thinking` is omitted, and neither omitted thinking display nor `thinking-display-titles-2026-12-01` eliminates output-rate billing for reasoning tokens; toggling `effort` per turn invalidates downstream caches; a `5m` TTL (`1.25x`) expires before every `6–9` minute tool return (`2 * 1.25x = 2.5x > 2.0x`); and skipping regression evaluations violates safe cutover practice.
- **When to Pick Which (Exam Hint):** Whenever `usage` shows `output_tokens` outnumbering `input_tokens` at `5x` output rates, ignore proposals whose main lever is input caching or raising `max_tokens`—look for pinned low `output_config.effort` plus concise `output_config.format`, paired with `1h` TTLs (`1h` before `5m`) only when inter-turn gaps exceed `5` minutes (`6–9` minutes) and interactive latency rules out Batch (`0.5x`).

</details>

---

## 9. Active Recall, Flashcards & Teach-Back Prompts

To lock in these distinctions before moving to hands-on labs, test yourself on the core numbers, failure modes, and model constraints below.

🧠 **Active Recall Check:** Try answering all prompts *before* checking the Answer Key below.

1. **Active Recall:** What are the exact four minimum cacheable token floors across Claude model families, and which models get a `0.05x` cache read multiplier instead of `0.1x`?
2. **Scenario Drill:** A team sends `135,000` input tokens per call to `claude-haiku-5-5` for document triage and wonders why their bill jumped dramatically compared to `80,000`-token calls. What happened, and what are the two fixes?
3. **Diagnostic Drill:** Your `claude-opus-4-7` service has a `1,600`-token static system prompt with `cache_control={"type": "ephemeral"}`, yet `cache_creation_input_tokens` and `cache_read_input_tokens` are both `0`. Why?
4. **Teach-Back Prompt:** Explain in 2–3 plain sentences why `temperature=0` (on non-thinking `4.5`/`4.6` models) does not guarantee bitwise-identical outputs, and how an engineer should enforce reliable structured output on `4.7+`/`5.x`.

### Active Recall Answer Key

1. **Minimum floors and read multipliers:** The four minimum cacheable prefix floors are `512` tokens (`claude-fable-5-2`, `opus-5-5`, `sonnet-5-5`, `haiku-5-5`), `1,024` tokens (`sonnet-4-6`, `sonnet-4-8`, `sonnet-5`), `2,048` tokens (`opus-4-7`), and `4,096` tokens (`opus-4-5`, `opus-4-6`, `haiku-4-5`). For cache reads, `claude-fable-5-2` uses a `0.025x` multiplier, `sonnet-5-5` and `opus-5-5` use a `0.05x` multiplier, and `haiku-5-5` and `4.x` models use a `0.1x` multiplier.
2. **Haiku 5.5 `>100K` cliff:** Crossing `100K` input tokens triggers a `5x` pricing cliff on `claude-haiku-5-5`. Fix this by either trimming or retrieving context below `100K` tokens or evaluating `claude-sonnet-5-5`.
3. **Below floor:** `claude-opus-4-7` requires a **`2,048`-token** minimum prefix floor. A `1,600`-token prefix silently skips caching.
4. **Non-determinism & structured reliability:** Even at `temperature=0` on non-thinking `4.5`/`4.6` models, parallel GPU floating-point reductions are non-associative and dynamic batching or MoE routing can flip near-tie token probabilities. On `4.7+`/`5.x` models (where sampling knobs are rejected per [Section 4.1](#41-generation-mechanics-and-model-options)), enforce structural reliability with `output_config={"format": ...}`, `output_config.effort`, and code-level schema validation.

---

## 10. Mastery Checklist & Remediation

Once you can answer those prompts without peeking, cement each calculation in code using the Domain 5 notebook and verify every skill on the checklist below.

### 10.1 Hands-On Labs: Adaptive Thinking, Cache Breakpoints, and Batch Cost Exercises

Practice every Domain 5 calculation and guard interactively in the [D5-Model-Selection-and-Optimization-Practice.ipynb](../Notebooks/D5-Model-Selection-and-Optimization-Practice.ipynb) notebook (**Part 1 Steps 1.1–1.3** run live `count_tokens()`, `cache_control`, and adaptive thinking calls first when configured; **Part 2** runs 100% offline at the end, with source hosted on [GitHub](https://github.com/dip4k/claude_cert_developer_foundation_prep)):

- **Live API Calls (`count_tokens()`, `cache_control` & Effort)** ([D5 Notebook](../Notebooks/D5-Model-Selection-and-Optimization-Practice.ipynb), Part 1 Steps `1.1–1.3`): Verifies token pre-flighting, ephemeral system caching, and adaptive thinking without sampling overrides.
- **Adaptive Thinking & Prefill Guard** ([D5 Notebook](../Notebooks/D5-Model-Selection-and-Optimization-Practice.ipynb), Part 2 Step `2.1`): Validates `thinking={"type": "adaptive"}` with `output_config.effort` while catching `budget_tokens` and prefill `HTTP 400` traps.
- **Tier Router & `Haiku 5.5` `>100K` Cliff** ([D5 Notebook](../Notebooks/D5-Model-Selection-and-Optimization-Practice.ipynb), Part 2 Step `2.2`): Routes workloads across `claude-haiku-5-5`, `claude-sonnet-5-5`, and `claude-opus-5-5` while enforcing the `>100K` pricing cliff.
- **Layered & Rolling Cache Breakpoints** ([D5 Notebook](../Notebooks/D5-Model-Selection-and-Optimization-Practice.ipynb), Part 2 Steps `2.3–2.4`): Verifies `Tools -> System -> Messages` ordering, model floors (`512`, `1,024`, `2,048`, `4,096`), and `usage` cache counters.
- **Batch `0.5x` + Cache Cost Attribution, TTFT & Bug-Hunt Labs** ([D5 Notebook](../Notebooks/D5-Model-Selection-and-Optimization-Practice.ipynb), Part 2 Steps `2.5–2.8`): Models per-tenant `usage` cost attribution (`0.5x` batch plus `0.05x`/`0.1x` cache multipliers), `TTFT` latency, and `unittest` challenge drills.

### 10.2 Mastery Checklist

- [ ] I configure `thinking={"type": "adaptive"}` and `output_config={"effort": ...}` on `4.7+`/`5.x` models and know manual `budget_tokens` returns HTTP `400` *(if missed, review [Section 4.1](#41-generation-mechanics-and-model-options))*.
- [ ] I know why `temperature=0` (on non-thinking `4.5`/`4.6` models) is not bitwise-deterministic. I know why `temperature`, `top_p`, and `top_k` return `400 invalid_request_error` on thinking modes and `4.7+`/`5.x` models. I can use `output_config.effort`, `output_config.format`, `max_tokens` (`128K` cap), and `client.messages.count_tokens()` *(if missed, review [Section 4.1](#41-generation-mechanics-and-model-options))*.
- [ ] I select model tiers using workload, latency SLA, and the `Haiku 5.5` `>100K` `5x` price cliff. I manage the 4 lifecycle stages (`Active -> Legacy -> Deprecated -> Retired`) with dated IDs and golden evals *(if missed, review [Section 4.2](#42-model-tier-selection-and-release-planning))*.
- [ ] I place cache breakpoints in `Tools -> System -> Messages` order and use rolling breakpoints for multi-turn chat. I know all four floors (`512`, `1,024`, `2,048`, `4,096`) and stack caching with the Batch API *(if missed, review [Section 4.3](#43-cost-diagnosis-and-layered-prompt-caching))*.
- [ ] I attribute token spend by `tenant_id`/`feature`/workspace key and benchmark `TTFT` separately from total latency *(if missed, review [Section 4.4](#44-cost-attribution-and-latency-measurement))*.

> **Diagnostics, Reliable Approach & Exam Perspective:**
> - **Diagnostics:** Drill [`AD05`](../Artifact-Diagnostics/Diagnostics.md), [`AD08`](../Artifact-Diagnostics/Diagnostics.md), [`AD15`](../Artifact-Diagnostics/Diagnostics.md), [`AD17`](../Artifact-Diagnostics/Diagnostics.md), [`AD18`](../Artifact-Diagnostics/Diagnostics.md), and [`AD25`](../Artifact-Diagnostics/Diagnostics.md) to trace `0%` cache hits, TTL ordering clashes (`1h` before `5m`), `Haiku 5.5` `>100K` cliffs, output-dominated cost (`5x`), and retired-model `404` migrations.
> - **Reliable Approach:** Measure `usage` first to isolate input vs. output cost drivers, order prefixes `Tools -> System -> Messages`, verify floors with `count_tokens()`, size `max_tokens` for thinking plus text, and stack Batch + `1h` caching on async jobs.
> - **Exam Perspective:** Compare Caching vs. Context Management and Batch vs. Realtime in [Comparison-Matrices.md](../Cheat-Sheets/Comparison-Matrices.md), and practice cost/tier triage in [Question-Analysis-Framework.md](../Scenario-Bank/Question-Analysis-Framework.md) and [Mock-Exam-14](../Mock-Exams/Mock-Exam-14-Verbose-Reading-Pressure-Hard.md).

---

## 11. Sources & Version Notes

*Verified `2026-12-01` against `CCDV-F` `v1.1` and `RESEARCH/SOURCE-LEDGER.md`.*

- [Exam Blueprint](../Exam-Blueprint.md) — Domain 5 (`12%`) covering `Generation Mechanics and Model Options`, `Model Tier Selection and Release Planning`, and `Cost Diagnosis and Optimization`.
- [Models Overview](https://platform.claude.com/docs/en/models/overview) — Model capabilities, output caps, and `1M` extended-context options.
- [Model Deprecations](https://platform.claude.com/docs/en/about-claude/models/model-deprecations) — Lifecycle dates, including `claude-sonnet-4-5-20250929` retiring `2026-11-30` and `claude-opus-4-5-20251101` retiring `2027-01-22`.
- [Pricing](https://platform.claude.com/docs/en/models-and-pricing/pricing) — Per-token rates and the `Haiku 5.5` `>100K` `5x` pricing cliff.
- [Adaptive Thinking](https://platform.claude.com/docs/en/build-with-claude/thinking) — Adaptive thinking (`thinking={"type": "adaptive"}`) and `output_config.effort` behavior.
- [Prompt Caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) — Minimum cacheable prefix floors, cache-read multipliers, and cache-aware `ITPM` rules.
- [Message Batches API](https://platform.claude.com/docs/en/build-with-claude/batch-processing) — `0.5x` asynchronous discount and batch operational limits.
- **Domain courses:** *Building with the Claude API* (Extended Thinking & Prompt Caching — [Claude Academy](https://academy.claude.com/courses/building-with-the-claude-api) · [Skilljar](https://anthropic-partners.skilljar.com/claude-with-the-anthropic-api)), *Claude Code in Action* (`/effort` & `/usage` — [Claude Academy](https://academy.claude.com/courses/claude-code-in-action) · [Skilljar](https://anthropic-partners.skilljar.com/path/claude-developer/claude-code-in-action)), *Choosing the right effort level in Claude Code* ([Skilljar](https://anthropic-partners.skilljar.com/choosing-the-right-effort-level-in-claude-code/488921)), *How context affects Claude's performance and cost* ([Skilljar](https://anthropic-partners.skilljar.com/how-context-affects-claudes-performance-and-cost)), *Tokens: why some inputs cost more than others* ([Claude Academy](https://academy.claude.com/tutorials/tokens-and-embeddings)), *Claude with Amazon Bedrock* ([Claude Academy](https://academy.claude.com/courses/claude-with-amazon-bedrock) · [Skilljar](https://anthropic-partners.skilljar.com/claude-in-amazon-bedrock)), *Claude on Google Cloud* ([Claude Academy](https://academy.claude.com/courses/claude-with-google-cloud-s-vertex-ai) · [Skilljar](https://anthropic-partners.skilljar.com/claude-with-google-vertex)), and partner-gated `CCDV-F` prep on [Anthropic Partner Academy](https://anthropic-partners.skilljar.com/).
- **Best practices:** Pin dated model IDs, gate model cutovers behind golden evaluations, and validate cache breakpoints before deployment ([GitHub Source Repository](https://github.com/dip4k/claude_cert_developer_foundation_prep)).
