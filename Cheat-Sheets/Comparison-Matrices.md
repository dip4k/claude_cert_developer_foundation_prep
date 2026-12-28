# ⚖️ Engineering Comparison Matrices (`CCDV-F v1.1`)

Use these nine decision matrices when two or more Anthropic API, Agent SDK, or architecture mechanisms look plausible on the surface. Each matrix compares **Purpose**, **Internal Mechanism**, **Appropriate Use Cases**, **Limitations**, and **Selection Criteria** so you can choose the right engineering trade-off without guessing.

> 🔗 **Companion Sheets:** See [Quick-Reference.md](./Quick-Reference.md) for syntax and numeric thresholds, and [Exam-Distractors-and-Lookalikes.md](./Exam-Distractors-and-Lookalikes.md) for rapid distractor elimination.

```mermaid
---
config:
  fontFamily: "Arial, sans-serif"
  flowchart:
    padding: 16
---
flowchart TD
    HUB["Nine CCDV-F Trade-Off Matrices"] -->|"Context & Spend"| CC["1. Context & Cost\n#1 Compaction vs Pruning\n#2 Cache vs Context\n#7-#8 Stream vs Batch"]
    HUB -->|"Testing & Triage"| EQ["2. Eval & Quality\n#3 Offline Eval vs Monitoring\n#4 Deterministic vs LLM Judge"]
    HUB -->|"Design & Guardrails"| AS["3. Architecture & Safety\n#5 Tools vs MCP vs Skills\n#6 Workflow vs Agent\n#9 Prompt vs Hook"]
```

---

## 1. Context Compaction vs. Summarization vs. Tool-Output Pruning vs. Fresh Session / Subagent Isolation

Long-running agents fail when stale tool payloads, superseded file reads, and intermediate reasoning accumulate in the context window. Choose the context-management mechanism based on whether you need to **preserve continuity**, **discard bulky payloads**, or **isolate noisy work**.

| Dimension | Server-Side Context Compaction (`compact_20260904`) | Application-Level Summarization (`/compact` or custom) | Tool-Output Pruning (`clear_tool_uses_20250919`) | Fresh Session / Subagent Isolation (`context: fork`) |
|---|---|---|---|---|
| **Purpose** | Keep a single long-running conversation inside context limits automatically when approaching a token threshold. | Condense older conversation turns into a structured handoff summary controlled by your application or CLI user. | Strip stale tool outputs (such as large `grep` or file-read payloads) while preserving the conversational reasoning arc. | Prevent noisy, high-volume subtasks from polluting the primary context window at all. |
| **Internal Mechanism** | Server-side context-management edit (`betas=["context-management-2025-06-27", "compact-2026-09-04"]`) replaces older turn history with a compact continuation state. | Model generates a summary block of prior turns; older messages are dropped and replaced with that summary in the next request. | Removes older `tool_result` blocks beyond a retention threshold (optionally paired with `clear_thinking_20251015`, which must appear **first** in `edits`). | Spawns a clean child context (subagent with empty memory or `SKILL.md` `context: fork`) and returns only a concise final result to the parent. |
| **Appropriate Use Cases** | Multi-hour coding or research sessions that still depend on the same evolving task thread. | Interactive Claude Code sessions (`/compact`) or custom harnesses needing domain-specific summary schemas (decisions, open files, constraints). | Tool-heavy agent loops where earlier search results or build logs are no longer needed once synthesized. | Independent subtasks (audits, log triage, parallel file inspections) or switching to an unrelated task (`/clear`). |
| **Limitations** | Invalidates prompt cache prefixes at the compaction boundary; note `compact-2026-01-12` is incompatible with `context-management-2025-06-27` (`HTTP 400`). | Lossy by nature: subtle constraints or exact numbers can be dropped unless explicitly pinned in the summary prompt or `CLAUDE.md`. | Cannot shrink a conversation dominated by long user/assistant prose rather than tool payloads; clearing invalidates cache at the clearing point. | Loses shared implicit history unless the parent explicitly passes required facts, schemas, and constraints in the child brief. |
| **Selection Criteria** | Pick when you want **zero custom summarization code** inside a single continuous Messages API thread. | Pick when **you control what must survive** (e.g., exact file paths, ticket IDs, test statuses) across a long task. | Pick when **tool payloads are the bloat driver** and you want to keep conversational turns intact. | Pick when **subtasks are noisy or independent**, or when switching tasks so zero drift carries over. |

---

## 2. Prompt Caching vs. Context Management

Teams often confuse **Prompt Caching** (making repeated prefixes cheaper and faster) with **Context Management** (keeping total tokens within window and accuracy bounds). They solve orthogonal problems and interact directly at cache breakpoints.

| Dimension | Prompt Caching (`cache_control`) | Context Management (`context-management` edits, pruning, compaction) |
|---|---|---|
| **Purpose** | Reduce input token cost (`90%` savings on cache reads) and Time to First Token (`TTFT`) across repeated requests. | Prevent context-window overflow (`HTTP 400`), attention dilution ("context rot"), and `>100K` tier price cliffs. |
| **Internal Mechanism** | Caches an **exact byte/token prefix** up to `4` breakpoints ordered `Tools -> System -> Messages` (minimum prefix floors: `512` tokens on `5.2`/`5.5`, `1,024` on `sonnet-4-6`/`4-8`/`sonnet-5`, `2,048` on `opus-4-7`, `4,096` on `opus-4-5`/`4-6`/`haiku-4-5`). | Mutates or bounds the active `messages` array by clearing old tool results, clearing old thinking blocks, compacting history, or resetting sessions. |
| **Appropriate Use Cases** | High-frequency requests sharing large static tools, system prompts, few-shot examples, or a stable reference corpus (`<= 80K`). | Long-running multi-turn agents, multi-step tool loops, or large-corpus workflows that exceed `80K–100K` tokens per turn. |
| **Limitations** | Any change before a breakpoint (reordered tools, changed `effort`, timestamps in system prompt, or `clear_thinking_20251015` without `keep`) causes **0% cache hits** and pays `1.25x` (`5m`) or `2.0x` (`1h`) write overhead. Also watch the **`20`-block lookback limit** and `~30%` denser tokenization on `4.7+`/`5.x`. | Pruning or compacting mid-session mutates earlier messages and **invalidates downstream prompt caches at the clearing point** (`keep` preserves recent thinking turns before that point). |
| **Selection Criteria** | Use when **prefix stability is high** and repeat volume justifies the `1.25x`/`2.0x` write cost; always verify token floors with `count_tokens()` first. | Use when **active context size or drift** degrades reasoning quality or threatens token limits—even if it occasionally busts a tail cache. |

---

## 3. Offline Evaluations vs. Production Monitoring

Passing a pre-release test suite does not guarantee production health, and production dashboards alone cannot prevent regressions before deployment.

| Dimension | Offline Evaluations (Golden Sets & Regression Suites) | Production Monitoring (Telemetry & Online Audits) |
|---|---|---|
| **Purpose** | Measure quality, accuracy, and schema compliance **before** shipping prompt, model, parameter, or tool changes. | Detect live latency spikes, cost anomalies, rate-limit saturation, format drift, and silent cohort degradation **after** deployment. |
| **Internal Mechanism** | Runs curated, labeled test cases (including edge cases and adversarial inputs) against candidate builds and computes deterministic or calibrated grader scores. | Logs structured request metadata (`model`, `stop_reason`, `usage.cache_read_input_tokens`, `p95` latency, `HTTP 429`/`529` rates) plus **5–10% stratified human audits**. |
| **Appropriate Use Cases** | Model snapshot upgrades, `effort`/`thinking` tuning, prompt revisions, retired-model (`HTTP 404`) migrations, and Continuous Integration and Continuous Delivery (`CI/CD`) release gates. | Tracking real-user distribution shift, spend-cap alerts (`429 enforced_spend_limit_reached`), and Simpson's Paradox across customer cohorts. |
| **Limitations** | Static datasets can grow stale and miss novel real-world phrasing, unexpected PDF layouts, or emerging adversarial inputs. | Reactive by nature: catches failures only after real users are affected, and raw logs lack ground-truth labels without human sampling. |
| **Selection Criteria** | **Mandatory before every release** or model/parameter change (change one variable at a time and run full per-slice regression checks). | **Mandatory continuously in production** to feed newly discovered failure cases back into the offline golden dataset. |

---

## 4. Deterministic Graders vs. Model-Based (LLM-as-Judge) Graders

Choosing the wrong grader type either creates brittle false failures on valid phrasing or hides silent regressions behind uncalibrated judge scores.

| Dimension | Deterministic Graders (Code, Schema, Assertions) | Model-Based Graders (`LLM-as-Judge`) |
|---|---|---|
| **Purpose** | Verify objective, exact, or structural invariants with `100%` repeatability and zero inference cost. | Evaluate nuanced quality criteria (faithfulness, tone, completeness, semantic equivalence) where no single string is uniquely right. |
| **Internal Mechanism** | Python assertions, JSON Schema / Pydantic validation, regex checks, exact ID matching, arithmetic checks, and final database state checks (`Outcome` grading). | A separate **fresh-instance** Claude judge scores candidate outputs against an explicit rubric, calibrated against human-labeled examples (`Cohen's kappa >= 0.70`). |
| **Appropriate Use Cases** | Tool call argument types, `stop_reason` checks, arithmetic totals, code unit tests, required citation presence, and database side-effect verification. | Open-ended summaries, customer support empathy, grounding faithfulness against source documents, and rubric-based code review. |
| **Limitations** | Fails on valid paraphrases or alternative valid tool sequences if over-specified (e.g., brittle `Transcript` string matching). | Costs tokens and latency; susceptible to **position bias** (use swapped-order validation) and **confirmation bias** if run in the same chat session. |
| **Selection Criteria** | **Default choice** whenever an objective check exists; run deterministic checks *before* any LLM judge to fail fast. | Use **only for subjective or semantic criteria**, always in a fresh instance, and never approve a judge whose held-out `kappa < 0.70`. |

---

## 5. Tools vs. MCP Resources vs. MCP Prompts (vs. Skills)

Exposing every capability as a custom function bloats tool schemas and blurs security boundaries. Match the capability mechanism to **who initiates it**, **where it runs**, and **whether it performs I/O**.

| Dimension | Custom / MCP Tools | MCP Resources | MCP Prompts | Agent Skills (`SKILL.md`) |
|---|---|---|---|---|
| **Purpose** | Execute actions or dynamic queries with side effects or live external API calls. | Expose read-only, URI-addressed context data (files, schemas, database records) to the host or model. | Provide reusable, parameterized prompt templates curated by an MCP server for user/host workflows. | Package portable, lazy-loaded procedural playbooks and domain conventions across sessions or teams. |
| **Internal Mechanism** | Model emits a `tool_use` block (or calls an `MCPServer` `@mcp.tool()`); runtime executes the function and returns `tool_result` / `CallToolResult` (`isError`). | Server exposes URIs via `resources/list` and `resources/read`; the host application decides when to attach them as context. | Server exposes named templates via `prompts/list` and `prompts/get`; typically user-initiated (e.g., slash commands). | Markdown `SKILL.md` (with optional `context: fork` and helper scripts) loaded on demand when the task matches its description. |
| **Appropriate Use Cases** | Creating tickets, querying live SQL/REST endpoints, running code, or sending notifications. | Supplying static or slowly changing reference docs, API specs, or logs without burning tool-call round trips. | Standardized team workflows tied to a specific MCP server (e.g., "Generate weekly incident report from Jira MCP"). | Multi-step team conventions (PR review checklist, security audit rubric) requiring no standalone external server. |
| **Limitations** | Every tool schema consumes context tokens (enable `tool_search` + `defer_loading` at **`>= 10` tools or `10,000` tokens** of definitions; accuracy drops sharply past `30–50` tools). Remember `strict: true` checks **shape only**. | Read-only by design; cannot mutate state or accept complex multi-step query parameters like a tool. | Not autonomously invoked mid-loop by Claude as a runtime action; depends on host/user selection. | Cannot host persistent external API credentials or serve multiple independent apps over HTTP like an `MCPServer`. |
| **Selection Criteria** | Pick when Claude must **autonomously trigger live I/O or state changes**; use `MCPServer` when shared across multiple apps. | Pick for **read-only URI context** that the host attaches cleanly without tool-loop overhead. | Pick for **server-bundled user templates** standardized around an MCP integration. | Pick for **portable procedural instructions** with zero external service maintenance. |

---

## 6. Fixed Workflows vs. Single-Agent vs. Multi-Agent Systems

Adding agents when a deterministic script works—or spawning multiple subagents when one clean context suffices—increases latency, cost, and failure modes.

| Dimension | Fixed Code-Driven Workflow | Single Bounded Agent | Multi-Agent System (Coordinator + Subagents) |
|---|---|---|---|
| **Purpose** | Execute a known, repeatable sequence of LLM calls and Python checks with maximum predictability and auditability. | Solve open-ended tasks where the exact number or order of tool calls is unknown at design time. | Decompose large, parallelizable, or high-isolation tasks across clean, specialized child contexts. |
| **Internal Mechanism** | Python controls the execution graph (prompt chaining, routing, parallel sectioning, or evaluator-optimizer loops) with explicit assertions between steps. | Single `while stop_reason == "tool_use"` loop or `ClaudeSDKClient` bounded by `max_turns` and `max_budget_usd`. | Coordinator spawns isolated subagents (each starting with **empty memory**, explicit brief, and scoped `tools` / `disallowed_tools`—never `allowed_tools`, which only auto-approves) and merges their outputs. |
| **Appropriate Use Cases** | Extract, Transform, Load (`ETL`) extraction pipelines, fixed 3-step document classifiers, and compliance workflows requiring deterministic audit trails. | Interactive debugging, exploratory repository search, or customer support triage with 3–10 dynamic tool steps. | Parallel code/security audits across independent modules, or **tool-less quarantine subagents** isolating untrusted input (`D7`). |
| **Limitations** | Cannot adapt if an unexpected edge case requires an unplanned investigative step outside the hardcoded graph. | Context accumulates tool outputs over long runs; mixing untrusted content with privileged tools in one context risks prompt injection. | Highest token cost, coordination overhead, and latency; subagents fail if the coordinator omits critical context from their brief. |
| **Selection Criteria** | **Default choice** when all steps are known upfront or strict error/audit tolerances apply. | Pick when **step sequence is dynamic** but fits comfortably in one bounded context window (`<= max_turns`). | Pick only when **parallelism, context isolation, or security quarantine** justifies coordination cost. |

---

## 7. Streaming vs. Non-Streaming Requests

Streaming improves perceived responsiveness and prevents HTTP gateway timeouts on long generations, while non-streaming simplifies short internal calls.

| Dimension | Streaming (`client.messages.stream(...)` / SSE) | Non-Streaming (`client.messages.create(...)`) |
|---|---|---|
| **Purpose** | Deliver incremental tokens to users immediately and keep long-running HTTP connections alive past proxy idle timeouts. | Receive the complete `Message` object in a single HTTP response for straightforward backend processing. |
| **Internal Mechanism** | Server-Sent Events (`SSE`) emit `message_start`, `content_block_start`, `content_block_delta` (`text_delta`, `thinking_delta`, `input_json_delta`), `content_block_stop`, `message_delta` (`stop_reason`), and terminal `message_stop`. | Client blocks until generation finishes and receives a single JSON `Message` with complete `content` blocks and `stop_reason`. |
| **Appropriate Use Cases** | Interactive chat UIs, long code/document generation, high `max_tokens` requests, and adaptive thinking responses that would otherwise hit 60s gateway timeouts. | Short backend classifications, structured JSON extractions (`<1K` output tokens), and internal workflow steps with no live UI. |
| **Limitations** | Requires stateful event handling: you must buffer `input_json_delta` per block index until `content_block_stop`, never treat `content_block_stop` as end-of-message, and handle mid-stream `error` events. | Higher Time to First Byte (`TTFB`); long generations risk load-balancer or reverse-proxy read timeouts. |
| **Selection Criteria** | Pick for **user-facing latency (TTFT)** or **long-running generations** where connection timeouts are a risk. | Pick for **short, headless backend calls** where simplicity outweighs incremental display. |

---

## 8. Batch Processing vs. Realtime Processing

Sending asynchronous bulk workloads through the realtime Messages API wastes `50%` of your budget and exhausts rate limits (`RPM`/`TPM`) needed for live users.

| Dimension | Batch Processing (`client.messages.batches.create`) | Realtime Processing (`client.messages.create` / `.stream`) |
|---|---|---|
| **Purpose** | Process large volumes of independent requests asynchronously at **`50%` lower token cost** without competing with live traffic. | Serve latency-sensitive requests immediately within interactive user or synchronous agent loops. |
| **Internal Mechanism** | Submits up to thousands of requests tagged with unique `custom_id` keys; results complete asynchronously (typically within 24 hours) and return out-of-order, reconciled by `custom_id`. | Synchronous HTTP/SSE request-response executed immediately against live workspace requests per minute (`RPM`), input tokens per minute (`ITPM`), and output tokens per minute (`OTPM`) rate limits. |
| **Appropriate Use Cases** | Nightly document indexing, offline evaluation runs on large golden sets, bulk catalog enrichment, and backfills. | Interactive chat, live customer support, synchronous tool-use loops, and sub-second or few-second Service-Level Agreement (`SLA`) endpoints. |
| **Limitations** | **Not compatible with Zero Data Retention (`ZDR`)**; `24`-hour turnaround window is unsuitable for interactive workflows; every item still requires valid `max_tokens >= 1`. | Full `100%` token pricing and subject to live `429 rate_limit_error` throttling during traffic spikes. |
| **Selection Criteria** | Pick whenever **latency tolerance is hours (`<= 24h`)**, requests are independent, and `ZDR` is not a hard blocker. | Pick whenever a **human or downstream system is waiting synchronously**, or when `ZDR` is contractually required. |

---

## 9. Prompt Instructions vs. Deterministic Guardrails

Relying on system-prompt warnings to enforce security or schema rules is one of the most common production and exam failures.

| Dimension | Prompt Instructions (`system` prompt / `CLAUDE.md`) | Deterministic Guardrails (Hooks, Schemas, Permissions, Proxies) |
|---|---|---|
| **Purpose** | Guide tone, reasoning strategy, domain conventions, and task goals where flexible judgment is needed. | Enforce **non-negotiable** security, safety, formatting, and authorization invariants regardless of model output or adversarial input. |
| **Internal Mechanism** | Probabilistic token conditioning in the `system` prompt or concatenated `CLAUDE.md` files. | Code-enforced boundaries (`Entry -> Reach -> Exit`): `PreToolUse` hooks (`on_failure="block"`, exit code `2`, never swallowing exceptions into `{}`), `settings.json` `deny` rules, `output_config.format` strict schemas, XML escaping, SSRF IP checks, `Bash`-only OS sandbox, and server-side `file_id` ownership maps. |
| **Appropriate Use Cases** | Explaining style guidelines, prioritization heuristics, domain vocabulary, and fallback phrasing (`"If unsure, say not found"`). | Blocking destructive SQL/shell commands, preventing PII exfiltration, enforcing JSON structure, and isolating untrusted retrieved text (`tools=[]`). |
| **Limitations** | **Advisory only**: vulnerable to indirect prompt injection, context drift in long sessions, and rare stochastic non-compliance. | Cannot judge semantic intent or nuanced policy exceptions; requires explicit engineering maintenance as tools evolve. |
| **Selection Criteria** | Use for **how Claude should think and communicate** when an occasional soft miss is tolerable. | **Mandatory** whenever a failure causes data leakage, unauthorized side effects (Insecure Direct Object Reference (`IDOR`), Server-Side Request Forgery (`SSRF`), or destructive writes), or downstream crashes. |

---

## Quick Decision Drill: Applying the Matrices

1. **Scenario:** An internal analytics pipeline classifies 50,000 support tickets overnight with a strict JSON schema, and the company has no `ZDR` requirement.
   - **Choice:** Use **Batch Processing** (`50%` cost savings, Matrix #8) with **Non-Streaming** requests (Matrix #7) and an **`output_config.format` Deterministic Guardrail** backed by Python post-validation (Matrix #9).
2. **Scenario:** A coding agent degrades after 40 turns because `grep` and test-log outputs fill `140K` tokens, while the `12K`-token system prompt and tools stay constant.
   - **Choice:** Use **Tool-Output Pruning** (`clear_tool_uses_20250919`, Matrix #1) paired with **Prompt Caching** on `Tools -> System` (Matrix #2), or **Subagent Isolation** (`context: fork`) for noisy test runs.
3. **Scenario:** A Retrieval-Augmented Generation (`RAG`) agent summarizes untrusted external web pages and has access to a `send_email` tool.
   - **Choice:** Use a **Tool-less Quarantine Subagent** (`tools=[]`, Matrix #6) paired with a **Deterministic `PreToolUse` Hook** or human confirmation gate (Matrix #9) rather than a system-prompt warning.
