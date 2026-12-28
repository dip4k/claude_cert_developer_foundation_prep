# ⚡ `CCDV-F` Quick-Reference Cheat Sheet (`v1.1`)

> 🎯 **How to Use This Sheet:** Keep this reference open while working through practice labs and `Mock-Exam-1` through `Mock-Exam-14` (`642` total items across [Mock-Exams/](../Mock-Exams/Mock-Exam-14-Verbose-Reading-Pressure-Hard.md) and [Question-Bank/](../Question-Bank/Questions.md)) to verify syntax, thresholds, and core patterns. On split-pane stems, jump straight to bug magnets (`cache_control` order, `message_stop` vs. `content_block_stop`, `output_config.format` + `citations`, `betas` ordering, and `PreToolUse` fail-closed guards). For side-by-side distractor traps and trade-offs, use [Exam-Distractors-and-Lookalikes.md](./Exam-Distractors-and-Lookalikes.md) and [Comparison-Matrices.md](./Comparison-Matrices.md). For consolidated prose notes, see [CCDV-F-One-Doc-Master-Notes.md](../Refreshers/CCDV-F-One-Doc-Master-Notes.md).

---

## 📋 1. Exam Logistics & Domain Weights (`v1.1`, Effective Dec 7, 2026)

- 📝 **Format & Passing Score:** The exam consists of **70 scenario-based items** (**60** scored items and **10** unscored pretest items) over **120 minutes**, which gives you roughly `1.7` minutes per question. You need a scaled score of **`720`** on a `100–1,000` scale to pass. Registration costs **`$125 USD`**, and certification remains valid for **12 months** with a free Partner Academy renewal assessment.
- 📊 **Domain Weights (Top 4 Domains Account for `64%` of the Exam):**
  - 🌐 **D2 Applications and Integration (`20%`)**, 🤖 **D1 Agents and Workflows (`17%`)**, ✍️ **D6 Prompt and Context Engineering (`15%`)**, and 💰 **D5 Model Selection and Optimization (`12%`)**.
  - 🧪 **D4 Eval, Testing, and Debugging (`10%`)**, 🛠️ **D8 Tools and MCP (`10%`)**, 💻 **D3 Claude Code (`8%`)**, and 🔒 **D7 Security and Safety (`8%`)**.

---

## 🤖 2. Agents, Workflows & Agent SDK (`D1` — `17%`)

| Topic | ✅ Correct `v1.1` Pattern | ❌ Common Exam Trap |
|---|---|---|
| **Workflow vs. Agent** | Choose a deterministic **Workflow** (`Prompt Chaining`, `Routing`, or `Parallelization`) when the steps are fixed and auditable. Reserve **Orchestrator-Workers** or a **Bounded Agent** (capped with `max_turns`) for open-ended investigations where the step count cannot be known in advance. | Teams mistakenly deploy an autonomous multi-agent swarm for a fixed 3-step pipeline, or split one small `4,000`-token contract across six tightly coupled subagents. |
| **SDK Entry Points & Telemetry** | Use **`query()`** for stateless one-shot tasks, and use **`ClaudeSDKClient`** (with `ClaudeAgentOptions` and `permission_mode`) when you need multi-turn state, custom tools, or hooks. Always consume `AssistantMessage` blocks until the final **`ResultMessage`**, which reports `.result`, `.is_error`, and `.num_turns`. | Developers sometimes pick `query()` when `PreToolUse` hooks are required, or try to read final run telemetry from `AssistantMessage` instead of waiting for `ResultMessage`. |
| **SDK Tools & `setting_sources`** | The Agent SDK includes built-in Claude Code tools (`Read`, `Write`, `Edit`, `Bash`, `Glob`, `Grep`, `Agent`). Use `allowed_tools` to auto-approve tools, `tools` to restrict which tools exist, and `disallowed_tools` to block specific tools. Register custom tools with `@tool` and `create_sdk_mcp_server()` (named `mcp__<server>__<tool>`). **`setting_sources` defaults to `["user", "project", "local"]`** (pass **`[]`** to disable all); passing `["user"]` alone replaces the default and ignores `./CLAUDE.md` and `.claude/settings.json`. | Passing `setting_sources=["user"]` causes the SDK to ignore repository `CLAUDE.md` files and hooks, and developers also confuse the SDK with the Raw Messages API (which has zero built-in tools). |
| **Deterministic Hooks** | Use **`PreToolUse`** hooks to intercept tool calls before execution by returning a `permissionDecision` (`"deny"`, `"defer"`, `"ask"`, or `"allow"`, where conflicts resolve as `deny > defer > ask > allow`, and `"allow"` never overrides Step 2 `deny` rules). Always set **`on_failure="block"`** without swallowing exceptions into `{}` so safety checks **fail closed**. In `default` mode without `can_use_tool`, the SDK denies unapproved calls. Use **`PostToolUse`** (`additionalContext`) + **`PostToolUseFailure`** for post-execution audits, and use **`Stop`** (`{"decision": "block"}`, checking `stop_hook_active`) to require missing final checks before finishing. | Relying on `"CRITICAL: NEVER..."` in the system prompt leaves enforcement probabilistic, letting a hook exception fail open (or swallowing it into `{}`) allows forbidden calls to run, and returning `{"decision": "block"}` from `PreToolUse` uses the wrong schema. |
| **Subagent Isolation & Resumption** | Subagents start with **empty memory (`[]`)**, so keep the topology flat (**hub-and-spoke**: one coordinator delegating directly to specialists), pass agreed facts explicitly in the handoff prompt, and spawn independent `Agent` calls in a single turn. When a follow-up question needs detail from a long document a subagent already read, **resume that subagent by its `agent ID`** instead of re-reading from scratch. | Letting 30k-token log searches pollute the orchestrator's context degrades reasoning, while spawning a fresh subagent forces it to re-read a 300-page document it already inspected. |
| **History, Loops & Compaction** | Preserve **`ThinkingBlock` (`signature`) verbatim**, replay `pause_turn` assistant turns unchanged, and terminate custom loops when **`stop_reason != "tool_use"`** (treating `"end_turn"` as finished). Place standing rules in project-root `CLAUDE.md` (which reloads after a **`compact_boundary`** event) and back hard bans with a hook or deny rule. | Stripping `thinking` blocks triggers `HTTP 400`, polling for a magic string like `TASK COMPLETE` can spin for 400 turns, and placing permanent rules only in turn-1 prompts risks losing them during compaction. |
| **Runtime Parity & Sandboxes** | Use **self-hosted `claude-agent-sdk`** on Google Vertex AI, Microsoft Foundry, or air-gapped Virtual Private Clouds (`VPCs`). On the First-Party (`1P`) Anthropic API, you can use **Claude Managed Agents** (`managed-agents-2026-04-01`, **excluded from `ZDR`/`HIPAA`**)—choosing a **self-hosted sandbox** when Anthropic should manage the loop while tools and network egress stay inside your private network. | Choosing **Claude Managed Agents** on **Vertex AI**, **Microsoft Foundry**, or **`ZDR`/`HIPAA`** fails because it is unsupported there, and choosing the default cloud sandbox fails when tools must reach private-network repositories. |

---

## 🌐 3. Messages API, Streaming, Vision & Resilience (`D2` — `20%`)

| Topic | ✅ Correct `v1.1` Pattern | ❌ Common Exam Trap |
|---|---|---|
| **Adaptive Thinking (`4.7+` / `5.x`)** | Enable **`thinking={"type": "adaptive"}`** and steer reasoning depth with **`output_config={"effort": ...}`** (`"low"`, `"medium"`, `"high"`, `"xhigh"`, or `"max"`; **`claude-sonnet-5-5` defaults to `"high"`**). | Passing manual `budget_tokens` or `thinking={"type": "disabled"}` (on `Opus 5.5`/`Sonnet 5.5`) returns `HTTP 400`. |
| **Structured Output & `tool_result` Layout** | Use **`output_config={"format": ...}`** on `.create()` (calling **`anthropic.transform_schema(schema)`** to strip unsupported constraints like `minimum` or `minLength` into descriptions), or **`output_format=PydanticModel`** on `.parse()` and `.stream()`. Check `stop_reason` (`end_turn` vs. `refusal`, `max_tokens`, or `schema_enforcement_failed`, which bills `HTTP 200` tokens) before `json.loads()`, and validate numeric/date bounds in Python post-parse. Place **all** parallel `tool_result` blocks in **one** `user` message **before** any `text` block. | Combining `output_config.format` with **Citations** returns `HTTP 400`, passing un-transformed `minimum` in raw `output_config.format` returns `HTTP 400`, assistant prefill on `4.6+` returns `HTTP 400`, and splitting parallel `tool_result` blocks across two `user` messages also fails with `HTTP 400`. |
| **Streaming (`SSE`) & Tool Deltas** | Use **`AsyncAnthropic`** (`async with client.messages.stream(...)`) in asynchronous services so network calls do not block the event loop. Consume the Server-Sent Events (`SSE`) stream until **`message_stop`** arrives, and read the final **`stop_reason`** from **`message_delta`**. Even if the initial HTTP status was `200`, a mid-stream `event: error` raises **`APIStatusError`**—discard the partial text and retry. Buffer `input_json_delta` `partial_json` per block `index` and parse only at **`content_block_stop`**. Replay `stop_reason == "pause_turn"` assistant turns unchanged. | Exiting the stream loop on `content_block_stop` cuts off text after a thinking block, saving partial drafts after an SSE `error` corrupts output, treating `pause_turn` as final ends server loops prematurely, and calling `json.loads()` on every `input_json_delta` risks dispatching truncated tool arguments. |
| **Retries & Error Semantics** | Retry transient **`429 rate_limit_error`** (honoring `Retry-After` and the **`x-should-retry`** header when `"true"`), **`5xx`**, **`529 overloaded_error`**, and timeouts using **exponential backoff with jitter**. Catch **`EnforcedSpendLimitReachedError` before `RateLimitError`** (it subclasses it!). Note **`server-side-fallback-2026-07-01`** retries safety `refusal` **only** (never `529`/`429`, never `reasoning_extraction`). | Retrying **`400`**, **`401`/`403`**, **`stop_reason == "refusal"`**, responses with `x-should-retry: false`, or **`429 enforced_spend_limit_reached`** wastes quota because none of those failures resolve on retry. |
| **Vision & Files API** | Pre-resize images to **`<= 1568px`** on the long edge (or **`2576px`** for `4.7+`/`5.x` high-resolution modes), because images above `2000px` in multi-image requests or `8000px` on any edge return `HTTP 400`. Crop to the region of interest and place the **image before the question text**. On the `1P` API, use the **GA Files API (`client.files.upload()`, `500 MB`)** (`files-api-2025-04-14` returns legacy shapes) with `document` blocks for PDF/text, convert `.docx` first, and pass `.csv` in **`container_upload`**; Bedrock and Vertex cap inline payloads at **`32 MB`**. | Sending uncropped `6000x4000` photos makes small corner handwriting illegible after downscaling, passing raw `.docx` or `.csv` files in `document` blocks triggers `HTTP 400`, and calling the **Files API** on **Microsoft Foundry** fails with `HTTP 400`. |
| **Application Boundary & CI Plugins** | The Raw Messages API is **stateless** (unlike `claude.ai` Projects or Claude Code), so your backend owns conversation history, Personally Identifiable Information (`PII`) scrubbing, and loading `CLAUDE.md` rules into `system`. On fresh Continuous Integration (`CI`) runners, run `claude plugin install` because `.claude/settings.json` alone only declares plugins. | Assuming `claude.ai` instructions or `CLAUDE.md` apply automatically to `/v1/messages` causes services to ignore team conventions, and skipping `claude plugin install` causes fresh CI jobs to fail on missing skills. |
| **Message Batches API** | Use the Batch API for a **`50%` cost discount** and a **`24h` Service Level Agreement (`SLA`)**, supporting up to **`100k` requests or `256 MB`** with **`29d` retention** (excluded from Zero Data Retention (`ZDR`)). Set valid per-item params (`max_tokens >= 1`), correlate outputs by **`custom_id`**, and resubmit only `expired` or `errored` items after fixing `invalid` requests. | Using the Batch API violates strict **`ZDR` or Health Insurance Portability and Accountability Act (`HIPAA`)** rules, passing `max_tokens=0` fails item validation, pairing results by line position scrambles outputs, and re-running the entire batch wastes money. |

---

## 💰 4. Model Selection, Cost & Prompt Caching (`D5` — `12%`)

- 🧱 **Cache Prefix Order & Mixed TTL Rules:** Prompt caching hashes an exact byte-for-byte prefix in the fixed order **`Tools -> System -> Messages`** (up to **4 breakpoints** within the **`20`-block lookback limit**). Use a **rolling breakpoint** (or top-level automatic caching) in long multi-turn conversations. Keep TTLs in **non-increasing order (`1h` blocks before `5m` blocks)**—conflicting TTLs on the same prefix return `HTTP 400`. Preflight lengths with zero-cost `client.messages.count_tokens()` (`4.7+`/`5.x` use **`~30%` denser tokenization**; **`inference_geo: "us"`** is `1.1x` on `4.6+`).
- 📏 **Minimum Token Floors** *(caching silently skips below these thresholds)*:
  - **`512` tokens:** `5.2` and `5.5` models
  - **`1,024` tokens:** `sonnet-4-6`, `4-8`, and `sonnet-5`
  - **`2,048` tokens:** `opus-4-7`
  - **`4,096` tokens:** `opus-4-5`, `4-6`, and `haiku-4-5`
- 💵 **Pricing, `TTL` & Cliffs:** A `5`-minute (`5m`) cache write costs **`1.25x`** base input and a `1`-hour (`1h`) write costs **`2.0x`**, while a cache read costs **`0.05x`** (`sonnet-5-5` / `opus-5-5`) or **`0.1x`** (`haiku-5-5` / `4.x`). Steady traffic that refreshes the cache within its Time To Live (`TTL`) yields roughly **`90%` prefix savings** (one write at `1.25x` followed by `999` reads at `0.1x`). Switch to **`1h` TTL** when tool calls take **6–9 minutes** between turns, because a `5m` cache expires before every next turn. Watch for **`claude-haiku-5-5`'s `5x` input price cliff above `100K` tokens**.
- 🧠 **`max_tokens` & Output-Dominated Cost:** The `max_tokens` parameter caps **thinking tokens and visible text together**. When a response ends with `stop_reason == "max_tokens"` and only one or two sentences of visible text, internal thinking tokens consumed the budget. Because output tokens cost **3x–5x** as much as input tokens, when `output_tokens` dominate spend (for example, `2,800` output tokens vs. `1,200` input tokens means output drives roughly `92%` of total cost), lower `output_config.effort` and remove prose using `output_config.format`.
- 📌 **Model Lifecycle & Sampling:**
  - **Pin dated snapshots & handle retirements (`HTTP 404`):** `claude-sonnet-4-5-20250929` retired `2026-11-30`; `claude-opus-4-5-20251101` retires `2027-01-22`. When a `Retired` model returns `HTTP 404 not_found_error`, never retry `404` or swap blindly to `-latest`—select an active dated snapshot, strip `budget_tokens`/`temperature`/prefill, and run **golden + slice regression evals** before cutover.
  - **Re-eval after model or parameter upgrades:** Never rely on aggregate averages alone when upgrading models or changing `output_config.effort`, `thinking`, `keep`, or schemas—change one variable at a time and re-run **golden + per-slice regression evals** plus cache/latency checks.
  - **No sampling params:** Never pass `temperature`, `top_p`, or `top_k`—they return `HTTP 400` on `4.7+`/`5.x`, extended thinking, and API version `2026-10-21`.
  - **Post-Blueprint `5.6` Delta (`claude-opus-5-6` / `claude-sonnet-5-6`, Dec 2026):** `5.5` is the `CCDV-F v1.1` baseline, but on `5.6` models structured outputs introduce **`stop_reason == "schema_enforcement_failed"`** (check `stop_reason` before `json.loads()`), `claude-sonnet-5-6` enables thinking by default, and `thinking-display-titles-2026-12-01` streams thinking titles instead of full summaries.

---

## ✍️ 5. Context Engineering, Grounding & Evals (`D6` `15%` & `D4` `10%`)

- 🧹 **Pruning, Thinking Clearing & Compaction:** Use **`clear_tool_uses_20250919`** to prune stale tool outputs, and pair it with **`compact-2026-09-04`** (`"type": "compact_20260904"`) for on-demand compaction—custom `instructions` **replace the default prompt** (forbid tool calls) and emit `stop_reason == "compaction"`. Never combine `compact-2026-01-12` (threshold compaction) with `context-management-2025-06-27` (`HTTP 400`). When also using **`clear_thinking_20251015`**, it must appear **first** in `edits` ahead of `clear_tool_uses_20250919` (`HTTP 400` otherwise); clearing thinking invalidates prompt caches at the clearing point. When switching to an unrelated task, start a **fresh session (`/clear`)**.
- 📚 **Full-Context vs. Hybrid `RAG`:** For a stable corpus that fits comfortably in context (**`<= 80K–100K` tokens**) with no per-user Access Control Lists (`ACLs`), place the full corpus behind a `cache_control` breakpoint. For huge (`> 100K` to millions of tokens), live-updating, or ACL-restricted corpora, use **Hybrid Retrieval-Augmented Generation (`RAG`)**—combining Best Matching 25 (`BM25`) keyword search, vector search, reranking, and pre-filter ACLs.
- 🏷️ **Prompt Revision, Structured Outputs & Grounding (`D6.2`–`D6.4`):**
  - Replace over-emphatic legacy instructions (`"CRITICAL: MUST ALWAYS"`) with calm, conditional guidance so newer models do not over-trigger tools on greetings.
  - Wrap untrusted sources in escaped XML tags (`<document id="...">`), require **`"not found"`** abstention when evidence is absent, and present conflicting figures side-by-side rather than averaging them. Citations return **1-indexed page numbers** for PDFs (`start_page_number`), **0-indexed character offsets** for plain text (`start_char_index`), and **`search_result_location`** blocks for search results (all-or-none per turn: guard with `if "NOT_FOUND" in answer or not citations:`). Verbatim **`cited_text` strings are excluded from `output_tokens` billing**.
  - Always check **`stop_reason`** (`max_tokens`, `refusal`, or `5.6` `schema_enforcement_failed`, which bills `HTTP 200` tokens) before calling `json.loads()`. Use `anthropic.transform_schema()` if starting from a schema with unsupported keywords (`minimum`, `minLength`), and validate **business rules in Python code** after parsing. For legacy endpoints that cannot use structured outputs, extract JSON from Markdown fences, validate against your schema, and run one bounded retry with the exact error before falling back.
- 📊 **`pass@k` vs. `pass^k`:** **`pass@k`** (`1 - (1 - p)^k`) measures whether at least `1` of `k` trials succeeds (useful when a human picks the winner), whereas **`pass^k`** (`p^k`) measures whether **all `k`** trials succeed (required for automated production workflows).
- 🎯 **Metrics & Layer Isolation (`D4`):** Optimize **Precision** when false positives are costly (such as blocking valid refunds), **Recall** when false negatives are dangerous (such as missed fraud tickets), and **F1** for balanced trade-offs. When debugging traces, **isolate integration-layer bugs first** (empty retrieval `[]`, **silent tool timeout returning `"{}"` with `is_error: false`**, comma-unsafe parsers turning `"1,250.00"` into `1.0`, or omitted tools on turn 2) before editing prompts; for `stop_details.category == "reasoning_extraction"`, fix the prompt (no fallback).
- ⚖️ **LLM-as-Judge, Upgrades & Stratified Audits:** Always run fast **Tier 1 deterministic `unittest`** property checks first, and never rely on character-exact string equality for sampled text. Calibrate an LLM-as-judge in a **fresh instance** with **`max_tokens=16000`** (`5.5` default `"high"` effort) against a **held-out** human-labeled set (`Cohen's κ >= 0.7`, tracking **imbalanced failure catch rate**). Re-run **golden + per-slice regression evals** after any upgrade, and keep **5–10% stratified human audits** against **Simpson's Paradox**.

---

## 🔒 6. Security & Guardrails (`D7` — `8%`)

- 🛡️ **Indirect Prompt Injection & `HITL`:** Treat emails, web pages, database notes, and Model Context Protocol (`MCP`) outputs as **untrusted data**: return fetched pages inside `tool_result` (never in `system`) and wrap untrusted text in `html.escape()` XML delimiters. Parse untrusted inputs inside a **tool-less quarantine subagent** (`tools=[]`), remove any unnecessary write tools (least privilege), and gate high-risk mutations with Human-in-the-Loop (`HITL`) approval (`"ask"` or `"defer"` paired with an out-of-band token) alongside backend Role-Based Access Control (`RBAC`).
- ⚙️ **Permission Evaluation Order (`bypassPermissions` vs. `PreToolUse`):** In the Agent SDK, permission checks run in a fixed five-step order: first **`PreToolUse` hooks**, then **`deny` and `ask` rules**, then **`permission_mode`**, then **`allow` rules**, and finally **`can_use_tool`**. Because `bypassPermissions` approves calls *before* `can_use_tool` is consulted, any invariant that must always hold (such as blocking `git push` to `main` or non-`SELECT` SQL) belongs in a **fail-closed `PreToolUse` hook** (`on_failure="block"`).
- 🧱 **Network, Path & Sandbox Defense (`Entry -> Reach -> Exit`):** Enforce **domain allowlists** inside `fetch_url` in code so injected prompts cannot exfiltrate data via query strings, and reject Server-Side Request Forgery (`SSRF`) targets such as private IPs and `169.254.169.254` metadata endpoints. Restrict Markdown chat-widget **`imageSources` / CSP `img-src`** to trusted hosts (`sanitizeHtml` alone does not block auto-fetched `![](https://...)` leaks). Canonicalize file paths (`Path.resolve()`) against `../` traversal, isolate bash execution with `srt` sandboxing (the built-in OS sandbox covers **`Bash` only**), and defend against jailbreaks with a classifier + clear `system` boundaries + repeat-attempt monitoring.
- 🔑 **API Key Hygiene & WIF:** Never embed `ANTHROPIC_API_KEY` in browser Single-Page Applications (`SPAs`) or mobile binaries. Proxy through an authenticated backend holding per-environment **workspace-scoped keys** (avoid the default workspace for production; reserve Admin keys strictly for org management). With **Workload Identity Federation (`WIF`)**, an exported **`ANTHROPIC_API_KEY` overrides** WIF credentials. On iOS/macOS only, Apple `App Attest` identifies the app without shipping a key.

---

## 🛠️ 7. Tools & MCP (`mcp>=2.3.0`, `D8` — `10%`)

- 🔌 **MCP Python SDK v2:** Import **`from mcp.server import MCPServer`** (renamed from `FastMCP`), **`Client(transport)`**, and **`streamable_http_client`** (renamed from `streamablehttp_client`). Test servers locally with **MCP Inspector** (`npx @modelcontextprotocol/inspector`), and treat **`ToolAnnotations`** (`readOnlyHint`, `destructiveHint`) as **untrusted advisory hints** rather than a security lock. On **`stdio`** transport, `stdout` is reserved for JSON-RPC—always log diagnostics to **`stderr`**.
- 🎛️ **Three MCP Primitives (Who Controls Each):** **Tools** are actions called by the model (`place_order`), **Resources** are read-only data attached by the host app (`catalog://schema`), and **Prompts** are templates invoked by the human user from a menu. Prefer **narrow session-scoped tools** (no `employee_id` arg) over generic SQL tools (`query_hr(sql)`).
- 🧭 **Capability Mechanism Selection:**
  - **Skill (`SKILL.md`):** Team-maintained multi-step procedure with no external I/O.
  - **Built-in Tool (`web_search`):** Vendor-hosted public capability.
  - **Custom Client Tool:** Single-app logic inside your private network.
  - **MCP Server & Connector:** Shared external I/O reused across multiple clients. Use `stdio` locally, or **Streamable HTTP (`2026-07-28` stateless)** with **OAuth 2.1** (`RFC 9728`/`8707`/`9207`) + `Origin` checks—never forward the user's MCP OAuth token downstream. The Messages API **MCP Connector** (`mcp_servers` + `mcp_toolset`) is **tools-only** over public `https://`.
- 🔧 **Tool Catalog Scale & Recovery:** Enforce irreversible thresholds (such as refunds over `$200`) in **tool or hook code**, not descriptions (`strict: true` checks **shape only**). Return **`is_error: true`** with an actionable hint on validation failures, and **`is_error: false`** on valid `0`-hit searches. When catalogs reach **`>= 10` tools or `10,000` tokens** of definitions (accuracy drops sharply past `30–50`), consolidate, prefix names, and enable **`tool_search`** with `defer_loading: true`.

---

## 💻 8. Claude Code (`D3` — `8%`)

Claude Code runs across **5 surfaces** (`CLI`, `desktop`, `IDE`, `web`, and `mobile`). Cloud sessions (`claude.ai/code`) start from a fresh repository clone and **do not read local `~/.claude/`** (use an environment **setup script** and **`claude --teleport`** for cloud-to-local handoff). In `CI`, include **`"type": "http"`** on remote `.mcp.json` entries, assert **`mcp_server_errors == []`** and **`permission_denials == []`** (`claude -p` exits `0` on both!), pass `--bare` or `--setting-sources user` on untrusted repos, use **`--resume <session_id>`** (never `--continue` / `continue_conversation=True`), and tag plugins as **`<plugin-name>--v<version>`**. Never trim Messages API history with raw `history[-N:]`—slice on a **complete turn boundary**.

### A. `CLAUDE.md` Memory (Concatenates — Additive Across Levels)
All `CLAUDE.md` files load and **concatenate** into context (more specific/local instructions appear alongside shared ones, rather than erasing parent files):

| Level | File Path | Scope & Behavior |
|---|---|---|
| **Enterprise / Managed** | System managed `CLAUDE.md` | Organization-wide standing guidance; cannot be removed by repos. |
| **Project (Shared)** | `./CLAUDE.md` or `./.claude/CLAUDE.md` | Committed to Git; shared with all teammates and `claude.ai/code` cloud sessions. |
| **Project (Local)** | `./CLAUDE.local.md` | Gitignored personal repo notes; local machine only. |
| **User (Global)** | `~/.claude/CLAUDE.md` | Personal preferences across all local repos (not read in cloud sessions). |
| **Path-Scoped Rules** | `./.claude/rules/*.md` (`paths:` glob) | Concatenates automatically **only** when Claude reads or edits matching paths (such as `**/*.test.ts`). |

### B. `settings.json` Configuration (Scalars Override; List Keys Merge)
Unlike `CLAUDE.md`, `settings.json` resolves **scalar keys by strict override** (`1` beats `2` beats `3`...), while **list keys (`permissions.allow`, `deny`, `ask`) merge across files** and evaluate **`deny` first, then `ask`, then `allow`**:

| Precedence | Source | Scope & Key Rules |
|---|---|---|
| **1 (Highest)** | **Enterprise Managed Policy** (`managed-settings.json`) | IT/Security lock; cannot be overridden by CLI flags, repos, or users. |
| **2** | **CLI Flags & Env Vars** | `--model`, `--allowedTools`, `--permission-mode`, and exported `ANTHROPIC_MODEL` (beats `settings.json` model pins). |
| **3** | **Local Project Settings** (`.claude/settings.local.json`) | Gitignored per-developer repo overrides (`auto`/`bypassPermissions` ignored here). |
| **4** | **Shared Project Settings** (`.claude/settings.json`) | Committed to Git (`allow`/`deny` rules, hooks, plugins); `auto`/`bypassPermissions` ignored here. |
| **5 (Lowest)** | **User Global Settings** (`~/.claude/settings.json`) | Personal defaults across local repos (not read in cloud sessions). |

> **⚠️ Two Critical CLI Traps:** (1) An exported `ANTHROPIC_MODEL` environment variable overrides `settings.json` model pins. (2) `@filename` mentions inject file text directly without calling a tool, so `PreToolUse` / `PostToolUse` hooks never see them.

### C. All 6 Permission Modes (`--permission-mode` / `permissions.defaultMode`)

| Mode | Behavior | When to Pick on Exam |
|---|---|---|
| **`default`** | Prompts before file edits and shell commands. | Interactive local work on sensitive repos. |
| **`acceptEdits`** | Auto-approves workspace file edits; still prompts for shell commands. | Fast interactive refactoring with shell review. |
| **`plan`** | Read-only exploration and planning; blocks writes and state changes. | Unfamiliar legacy codebase exploration before editing. |
| **`auto`** | Background classifier approves low-risk actions and blocks/prompts risky ones. | Balanced autonomous local runs (ignored in repo `settings.json`). |
| **`dontAsk`** | Auto-denies any tool not in explicit `allow` rules; never prompts. | **Unattended CI** (on untrusted CI folders, pass allow rules via `--allowedTools` or user/managed settings). |
| **`bypassPermissions`** | Skips all prompts (`--dangerously-skip-permissions`). | **Isolated ephemeral containers only**; `PreToolUse` hooks still run and block, while `can_use_tool` is bypassed. |

- 🧩 **Sessions & Extensions:** On shared CI checkouts, capture `session_id` from `--output-format json` and pass **`--resume <session_id>`** (not `--continue`). Set **`disable-model-invocation: true`** on side-effecting `SKILL.md` workflows (like prod deploys), and bundle skills, subagents, hooks, and `.mcp.json` (`${ENV_VAR}` placeholders) into a **Plugin** (only `plugin.json` inside `.claude-plugin/`; plugin subagents ignore `hooks`/`mcpServers`/`permissionMode`), running `claude plugin install` on fresh CI runners. Keep personal MCP servers in `~/.claude.json`.

> 🎯 **Look-Alike Pairs, HTTP Error Matrix & Red-Flag Distractors:** See [Exam-Distractors-and-Lookalikes.md](./Exam-Distractors-and-Lookalikes.md) for side-by-side distractor elimination tables.

---

## 💻 9. High-Yield Code, Response & CLI Patterns (`D1`–`D8`)

### A. Messages API Response, `SSE` Terminal Check & Token Accounting (`D2`, `D5`)
```python
# EXAM: Always branch on stop_reason and filter blocks by block.type (ThinkingBlock is often at index 0)
if response.stop_reason == "tool_use":
    tool_calls = [block for block in response.content if block.type == "tool_use"]
elif response.stop_reason == "end_turn":
    reply_text = "".join(block.text for block in response.content if block.type == "text")

# EXAM: count_tokens() has zero inference cost—use it to check the 100K Haiku cliff & cache floors
preflight_tokens = client.messages.count_tokens(model="claude-haiku-5-5", messages=messages).input_tokens
total_input_tokens = (
    response.usage.input_tokens
    + (response.usage.cache_creation_input_tokens or 0)  # 1.25x (5m) or 2.0x (1h) write cost
    + (response.usage.cache_read_input_tokens or 0)       # 0.05x–0.1x read cost
)
# EXAM: tool_choice modes: "auto" | "none" | "any" | {"type": "tool", "name": "..."}
# With thinking enabled, ONLY "auto" or "none" is valid ("any" -> HTTP 400).
# Add "disable_parallel_tool_use": True inside tool_choice to enforce at most 1 tool call per turn.
```
- **What constitutes a full response:**
  - **Non-streaming:** Verify `HTTP 200` and `stop_reason == "end_turn"`.
  - **Streaming:** Consume events until **`message_stop`** with no mid-stream `event: error`. Read `stop_reason` from **`message_delta`**, and buffer `input_json_delta` per block `index` until `content_block_stop`.
- **`429` error body check:** Retry `error.type == "rate_limit_error"` with jittered backoff, and **never** retry `"enforced_spend_limit_reached"`.

### B. `claude-agent-sdk` Stream, Subagent & Hook Return Shapes (`D1`, `D7`)
```python
# EXAM: Wait for terminal ResultMessage (do not stop on first AssistantMessage).
# Subtypes: "success" | "error_max_turns" | "error_max_budget_usd" | "error_during_execution"
async for message in client.receive_response():
    if isinstance(message, AssistantMessage):
        text_blocks = [block.text for block in message.content if isinstance(block, TextBlock)]
    elif isinstance(message, ResultMessage):
        assert not message.is_error and message.subtype == "success", message.result

# EXAM: tools=[] creates a tool-less quarantine subagent for untrusted input (prompt injection defense)
quarantine = AgentDefinition(description="...", prompt="...", tools=[])
# EXAM: PreToolUse hook return shape (always set on_failure="block" on HookMatcher so errors fail closed):
{
    "hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny",  # Priority: deny > defer > ask > allow
        "permissionDecisionReason": "...",
    }
}
# EXAM: Stop hook return shape (never return {"decision": "block"} from PreToolUse):
{
    "decision": "block",
    "reason": "Run unit tests before finishing.",
}
```

### C. Claude Code Session, MCP & Headless `CI` Commands (`D3`)
```bash
claude -c                                    # Continue most recent session (single-user local only; races in shared CI)
claude -r [id|name|path]                     # EXAM: use --resume <session_id> in shared CI; supports picker, /rename, or --from-pr
claude -r "auth-refactor" --fork-session     # EXAM: branches resumed session into new ID without mutating original history
claude -w feature-oauth                      # Isolated Git worktree for parallel editing without file collisions
claude mcp add --scope project orders -- uv run orders_mcp.py   # Writes ./.mcp.json (--scope user/local writes ~/.claude.json)
# EXAM: -p is headless, --bare skips local hooks/CLAUDE.md, dontAsk denies unapproved tools (safe for CI)
claude -p "Audit diff" --bare --tools "Read,Grep" --allowedTools "Read,Grep" --permission-mode dontAsk --output-format json
claude -p "Stream audit" --permission-mode dontAsk --output-format stream-json --verbose  # --verbose is REQUIRED with -p + stream-json
# JSON output fields to check: {"type":"result","subtype":"success","is_error":false,"session_id":"..."}
```
- **Interactive commands:** Use `/clear` when starting a new unrelated task, `/compact` to summarize the same long task, `/rename <name>` to name a session for `--resume`, and `/context`, `/cost`, `/permissions`, or `/mcp` to inspect runtime state.

### D. MCP `CallToolResult`, `tool_search` & Context Betas (`D6`, `D8`)
```python
# EXAM: MCP CallToolResult uses camelCase (isError); Messages API tool_result uses snake_case (is_error).
# Valid 0-hit searches MUST return false (return true only on timeouts, crashes, or permission errors).
{
    "isError": False,
    "content": [{"type": "text", "text": "{\"count\": 0, \"orders\": []}"}],
}
{
    "type": "tool_result",
    "tool_use_id": "toolu_01N8",
    "is_error": False,
    "content": "{\"count\": 0}",
}

# EXAM: At >= 10 tools or 10K tokens of definitions, defer specialist schemas until tool_search discovers them
tools = [
    {"type": "tool_search_tool_bm25_20251119", "name": "tool_search_tool_bm25"},
    core_tool,                          # Keep >= 1 core tool non-deferred
    {**spec_tool, "defer_loading": True},
]
# Test local MCP server interactively: npx @modelcontextprotocol/inspector
```
