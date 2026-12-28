# 🚀 `CCDV-F` Pre-Exam Refresher (15–30 Minute Rapid Review)

> 🎯 **Before You Sit the Exam:** Use this 15-minute rapid drill alongside [Exam-Distractors-and-Lookalikes.md](../Cheat-Sheets/Exam-Distractors-and-Lookalikes.md), [Comparison-Matrices.md](../Cheat-Sheets/Comparison-Matrices.md), and [Technical-Glossary-and-Checklists.md](./Technical-Glossary-and-Checklists.md) right before your Pearson VUE session. For the full single-document study read, see [CCDV-F-One-Doc-Master-Notes.md](./CCDV-F-One-Doc-Master-Notes.md) ([Printable PDF](./CCDV-F-Pre-Exam-Refresher-Printable.pdf)).

---

## ⚡ 1. Ten-Second Decision Rules

```mermaid
---
config:
  fontFamily: "Arial, sans-serif"
  flowchart:
    padding: 16
---
flowchart TD
    S["Exam Symptom"] -->|"Loop / Bypass"| D1["D1/D7: stop_reason\n+ PreToolUse"]
    S -->|"400 / 429 / SSE"| D2["D2: message_stop\nNo Retry 400"]
    S -->|"Cost / Format"| D5["D5/D6: Cache Order\n+ output_config"]
    S -->|"Eval / Tool"| D4["D4/D8: Fix Harness\n+ isError=False"]
```
Match the failing symptom to its architectural layer first, then pick the smallest deterministic fix.

1. **🤖 Workflow vs. Agent (`D1`):** Are all steps known at design time? Pick a **Workflow**. Need open-ended exploration? Pick a **Bounded Agent** (`max_turns`).
2. **🛡️ Enforcing Rules (`D1`/`D7`):** Never trust a prompt alone for security or compliance—always use a **Deterministic Hook** (`PreToolUse`, `on_failure="block"`, Claude Code exit code `2`).
3. **📡 Streaming Bug (`D2`):** Response cut off mid-stream? Check **`message_stop`** (not `content_block_stop`) and read **`message_delta.delta.stop_reason`**.
4. **💰 Prompt Caching `0%` Hit Rate (`D5`):** Breakpoint placed after the user query? Move breakpoints earlier in **`Tools -> System -> Messages`** order by change cadence.
5. **🛠️ Wrong Tool Argument (`D8`):** Model passes a customer name instead of an ID? Fix the **tool description, format example, and structured error**, not a system-prompt plea or a duplicate tool.
6. **🧭 Mechanism Selection (`D8`):** Portable playbook (no external I/O) → **Skill** (`SKILL.md`). Shared external API → **`MCPServer`**. Single-app logic → **Custom Tool**.
7. **⚠️ HTTP `400` on `5.x` (`D5`/`D2`):** Remove `budget_tokens` (use `thinking={"type": "adaptive"}` with `output_config={"effort": ...}`) and remove **assistant prefill** (`4.6+`).
8. **🔒 Prompt Injection (`D7`):** Wrap untrusted data in XML tags, isolate it in a **tool-less quarantine subagent** (`tools=[]`; never `allowed_tools=[]`, which only auto-approves), and enforce least-privilege **hooks**.
9. **🔑 API Keys (`D7`):** Use a **server-side proxy** (never client bundles) with **workspace-scoped keys** per environment (`dev`, `staging`, `prod`), never shared Admin keys.
10. **🧪 Eval Failures (`D4`):** Isolate the **integration layer** (retriever `top_k=0`, streaming, schema) before rewriting prompts. Calibrate LLM-as-judge against human-labeled golden sets (`κ >= 0.7`).

---

## 🧠 2. Rapid-Fire Flashcards (All 8 Domains)

| 💬 Prompt / Exam Clue | 🎯 Instant Answer |
|---|---|
| What is the terminal SSE event in Messages API streaming? | **`message_stop`** (and read `stop_reason` from **`message_delta`**). |
| What are the 4 prompt-caching minimum token floors? | **`512`** (`5.2`/`5.5`), **`1,024`** (`sonnet-4-6`/`4-8`/`sonnet-5`), **`2,048`** (`opus-4-7`), **`4,096`** (`opus-4-5`/`4-6`/`haiku-4-5`). |
| Where is the `claude-haiku-5-5` pricing cliff? | Above **`100K` input tokens** (`5x` price jump—trim context or switch to `claude-sonnet-5-5`). |
| Which cloud platform rejects Files API and Agent Skills with `400`? | **Microsoft Foundry**. Note that **Claude Managed Agents** is unsupported on **Vertex AI** and **Microsoft Foundry** (and excluded from **`ZDR`/`HIPAA`**), and is in Public Preview on **Bedrock** via AgentCore. |
| When do you switch from `query()` to `ClaudeSDKClient` in `claude-agent-sdk`? | Use **`query()`** for one-shot stateless tasks, and use **`ClaudeSDKClient`** for multi-turn state, custom tools, or hooks. Preserve **`ThinkingBlock`** signatures and **`pause_turn`** turns verbatim. |
| How does the Raw Messages API boundary differ from `claude.ai` or Claude Code? | Raw Messages API is **stateless** (`application boundary`): your app owns history, PII scrubbing, and tools, whereas `claude.ai` Projects / Claude Code load surface context automatically. |
| What replaced `FastMCP` in `mcp>=2.0.0`/`2.3.0`, and how is remote HTTP secured? | **`MCPServer`** (`from mcp.server import MCPServer`) and **`streamable_http_client`** (stateless `2026-07-28`) secured with **OAuth 2.1 (`RFC 8707`/`9207`)** and an **`Origin`** header check—never forward the user's MCP OAuth token downstream. Use **`tool_search`** at **`>= 10` tools or `10K` tokens** of definitions (accuracy drops past `30–50`). |
| Who controls MCP Tools, Resources, and Prompts? | **Tools** are called by the model, **Resources** are attached by the host application, and **Prompts** are templates invoked by the user. |
| Can you combine `output_config.format` with Citations? | **No**—they are incompatible in one request (use a 2-step pipeline: cite first, extract JSON second). |
| Can you combine `compact-2026-01-12` with pruning, or place `clear_tool_uses_20250919` before `clear_thinking_20251015`? | **No**—pair `clear_tool_uses_20250919` only with **`compact-2026-09-04`**, and put **`clear_thinking_20251015` first** in `edits` (clearing thinking invalidates prompt caches at the clearing point unless preserved via `keep`). |
| Can you mix automatic `5m` and explicit `1h` cache TTLs, or place `5m` before `1h`? | **No**—cache TTLs in a prefix must be **non-increasing (`1h` before `5m`)** and consistent; check prefix floors cleanly beforehand using zero-cost **`count_tokens()`**. |
| How do `transform_schema()` and `schema_enforcement_failed` (`5.6`) differ (`D6.3`)? | **`anthropic.transform_schema()`** strips unsupported JSON keywords (`minimum`, `minLength`) into descriptions to avoid `HTTP 400`, whereas runtime `stop_reason == "schema_enforcement_failed"` returns **`HTTP 200` and bills tokens**—always inspect `stop_reason` before `json.loads()`. |
| Do verbatim `cited_text` strings count toward `usage.output_tokens`? | **No**—Citations `cited_text` strings are extracted verbatim from the source document and excluded from `output_tokens` billing. |
| What is the difference between `pass@k` and `pass^k`? | **`pass@k`** measures whether at least `1` of `k` attempts succeeds, whereas **`pass^k`** measures whether all `k` attempts succeed. |
| When do you optimize Precision vs. Recall vs. F1? | Optimize **Precision** when false positives are costly (such as auto-refunds), **Recall** when false negatives are dangerous (such as safety or fraud), and **F1** for balanced tradeoffs. |
| How do you secure untrusted inputs and high-risk tool calls? | Parse untrusted data in a **tool-less quarantine subagent** (`tools=[]`), validate URLs against Server-Side Request Forgery (**`SSRF`**), apply **`Entry -> Reach -> Exit`** exposure scoping, remember the built-in OS sandbox covers **`Bash` only**, and gate high-risk writes via Human-in-the-Loop (**`HITL`**, `"ask"`/`"defer"`). |
| Which Claude Code config wins in a conflict? | **`settings.json` scalar keys override** (**Managed Policy** > CLI Flags / `ANTHROPIC_MODEL` > `.claude/settings.local.json` > `.claude/settings.json` > `~/.claude/settings.json`), while **list keys (`permissions.allow`/`deny`/`ask`) merge** across files (`deny > ask > allow`). **`CLAUDE.md` files concatenate** additively. |
| What are the 6 Claude Code permission modes? | **`default`** (prompt all)<br>**`acceptEdits`** (auto-edit, prompt shell)<br>**`plan`** (read-only)<br>**`auto`** (classifier)<br>**`dontAsk`** (deny unless allowlisted—best for CI)<br>**`bypassPermissions`** (isolated containers only, where `PreToolUse` still blocks) |
| When should you use the Message Batches API? | Latency-tolerant bulk jobs (**24h** window, **`50%`** discount, **`29d`** retention, **no Zero Data Retention (`ZDR`)**)—never for live Service Level Agreements (`SLAs`). |
| What fails with `400` on `4.6+` / `4.7+` / `5.x`? | Assistant prefill (`4.6+`), manual `budget_tokens` (`4.7+`/`5.x`), `thinking={"type": "disabled"}` (`Opus 5.5`/`Sonnet 5.5`), **`temperature` / `top_p` / `top_k`** (`4.7+`/`5.x` or with thinking), forced `tool_choice={"type": "tool"}` (`5.5`), and `output_config.format` + `citations` together. |
| How should you revise failing prompts and parse fallback JSON (`D6.2`–`D6.4`)? | Revise prompts from regression evals using realistic edge-case **few-shot** examples. Wrap fallback text in **defensive fence-stripping and Pydantic** validation, and require **`"not found"`** when evidence is absent. |
| How do `--allowedTools` vs. `--tools`, and Skills vs. Plugins differ (`D3`)? | `--allowedTools` auto-approves without prompting, whereas `--tools` restricts available built-ins. Distribute team bundles of Skills, Hooks, and Commands as a **Plugin** (`.claude-plugin/plugin.json`). |
| Why use `clear_tool_uses_20250919` vs. `compact-2026-09-04`, and a fresh-instance reviewer? | `clear_tool_uses_20250919` prunes noisy tool outputs (never mix with `compact-2026-01-12`—use `compact-2026-09-04`). Always send code and failing tests to a **fresh instance** to avoid confirmation bias, and calibrate judges (**Cohen's `κ >= 0.7`**). |
| What is the difference between `429 rate_limit_error`, `enforced_spend_limit_reached`, `refusal`, and `x-should-retry`? | Retry `rate_limit_error` (or `x-should-retry: true`) with backoff and jitter. Catch **`EnforcedSpendLimitReachedError` before `RateLimitError`** (it subclasses it!), and **never retry** it, `x-should-retry: false`, or `stop_reason == "refusal"` (`server-side-fallback-2026-07-01` retries safety `refusal` only, never `529`/`429`, and never `reasoning_extraction`). |
| How do Raw Messages API and `claude-agent-sdk` differ on tools and response parsing? | The Raw API has **`0` built-in tools** and returns `Message.content` (filter by `block.type` instead of indexing `content[0]`). By contrast, `claude-agent-sdk` includes Claude Code tools (`allowed_tools` / `permission_mode`), loads `["user", "project", "local"]` (`CLAUDE.md`) by default unless restricted via **`setting_sources`** (`[]` disables all), names custom MCP tools **`mcp__<server>__<tool>`**, and streams **`AssistantMessage`** followed by **`ResultMessage`**. |
| How do you limit Claude to 1 tool call per turn, or enforce JSON in headless Claude Code? | Messages API: **`tool_choice={"type": "auto", "disable_parallel_tool_use": True}`**. Claude Code CLI: **`claude -p ... --output-format json --json-schema '{...}'`** (and **`--fork-session`** to branch `--resume`). |
| Are MCP `ToolAnnotations` (`readOnlyHint`, `destructiveHint`) a security boundary? | **No**—they are untrusted advisory hints. Enforce security in `PreToolUse` hooks and sandboxes. |
| Why keep 5–10% stratified human audits when overall accuracy is 98%? | **Simpson's Paradox**—a 98% overall average can hide a 40% failure rate on rare cohorts. |
| What evals must run after a model upgrade, parameter change (`effort`/`thinking`), or retired model (`HTTP 404 not_found_error`)? | Change one variable at a time, strip legacy `budget_tokens`/`temperature`/prefill if upgrading to `5.x`, never retry `404` or swap blindly to `-latest`, and gate rollout on **golden-set + per-slice regression evals** (`κ >= 0.70`, `pass^k`, `cache_read`, `p95` latency). |
| How do you renew `CCDV-F` after 12 months? | Free, non-proctored renewal assessment on **Anthropic Partner Academy** before expiration. |

---

## ⏱️ 3. Domain-Weight Pacing Cues (`120`-Minute / `70`-Item Live Exam)

The exam has **70 items** (`60` scored + `10` unscored pretest) with a **`720`** passing score (`100–1,000` scale). The top four domains (**D2**, **D1**, **D6**, **D5**) account for **`64%`** of your total score. Budget roughly **90 seconds per question** (`~105 minutes` for the first pass), reserving **15 minutes** at the end to review flagged `Select TWO` and multi-constraint architecture items.

| Domain | Weight | Items (~70) | Time Budget | 🔍 Pacing & Triage Focus |
|---|---:|---:|---:|---|
| 🌐 **D2** Applications & Integration | `20%` | `~14` | `~21 min` | **Highest weight:** verify SSE events (`message_delta` vs. `message_stop`), cloud parity (`Foundry`/`Bedrock`/`Vertex`), and `429`/`400` codes. |
| 🤖 **D1** Agents & Workflows | `17%` | `~12` | `~18 min` | Spot workflow-vs-agent cues, `PreToolUse` hooks (`on_failure="block"`), and `ThinkingBlock` signature preservation. |
| ✍️ **D6** Prompt & Context Engineering | `15%` | `~10–11` | `~16 min` | Watch for incompatible pairs (`output_config.format` with Citations, or `compact-2026-01-12` with pruning) and `/clear` vs. `/compact`. |
| 💰 **D5** Model Selection & Optimization | `12%` | `~8–9` | `~13 min` | Check cache floors (`512`/`1,024`/`2,048`/`4,096`), `Tools -> System -> Messages` order, `>100K` Haiku cliff, and `adaptive` thinking. |
| 🧪 **D4** Eval, Testing & Debugging | `10%` | `~7` | `~10 min` | Separate `pass@k` vs. `pass^k`, isolate integration bugs before rewriting prompts, and calibrate judges (`κ >= 0.7`). |
| 🛠️ **D8** Tools & MCP | `10%` | `~7` | `~10 min` | Distinguish `MCPServer` vs. `SKILL.md` vs. custom tool, `isError` (0 hits = `false`), and `strict: true` schemas. |
| 💻 **D3** Claude Code | `8%` | `~5–6` | `~8–9 min` | Check **5 surfaces** (`CLI`, `desktop`, `IDE`, `web`, `mobile`), precedence (`Managed Policy` > `CLI Flags` > `settings.local.json` > `settings.json` > `~/.claude/settings.json`), `dontAsk` vs. `bypassPermissions`, and `-p` flags. |
| 🔒 **D7** Security & Safety | `8%` | `~5–6` | `~8–9 min` | Eliminate prompt-only security options. Enforce server-side proxies, workspace-scoped keys, and tool-less quarantine subagents. |
| 🔄 **Review Buffer** | — | Flagged | `~15 min` | Re-read `Select TWO` stems to confirm you selected **two** answers and respected every binding constraint. |

---

## 🗣️ 4. Teach-Back Prompts (Explain in 60 Seconds Without Notes)

If you can explain each of these five mechanisms out loud in plain English, you are ready for the hardest scenario questions on `CCDV-F`:

1. **📡 Streaming Assembly & Truncation (`D2`):** Explain why stopping on `content_block_stop` breaks multi-block responses (such as adaptive thinking followed by text or tool use), and walk through how `message_delta.delta.stop_reason` and `message_stop` work together.
2. **🧱 Layered Prompt Caching (`D5`):** Explain three rules aloud:
   - Why caching requires an exact byte-for-byte prefix match.
   - Why putting `cache_control` after the user query yields `0%` cache reads.
   - How `Tools -> System -> Messages` ordering and model floors (`512` to `4,096`) drive cache hits.
3. **🛡️ Deterministic Guardrails vs. Prompts (`D1` / `D7`):** Explain why a system-prompt instruction cannot guarantee safety against indirect prompt injection, and describe how a tool-less quarantine subagent plus a `PreToolUse` hook (`on_failure="block"`, exit code `2`) closes that gap.
4. **🧭 Capability Mechanism Selection (`D8` / `D3`):** Contrast a **Skill** (`SKILL.md`), a **custom Messages API tool**, a **built-in tool**, and a remote **`MCPServer`** (`mcp>=2.3.0`), giving one concrete scenario where each is the only clean architectural choice.
5. **📊 Diagnosing `pass@k` vs. `pass^k` (`D4`):** Explain what it means when an agent scores `pass@4 = 0.92` but `pass^4 = 0.38`, and name two engineering fixes (one in the tool/harness layer, one in evaluation) that close the reliability gap.

---

## ✅ 5. Exam-Day 60-Second Triage Checklist (Constraint-First / Read Backwards)

On the updated `v1.1` exam (**70 lengthy scenario items in 120 minutes**, ~1.7 min/item), many items arrive as **5–8 question shared-scenario clusters** sharing one long architectural brief. Reading top-to-bottom on every item burns time. Use **Read Backwards / Constraint-First triage**:
- 🎯 **Step 0 — Read the Final Question Line First:** Read the last sentence (*"Which fix addresses the root cause?"*) before the long scenario paragraph so you know what defect you are hunting for.
- 🗂️ **Step 1 — Shared-Scenario Cluster Pass (5–8 Questions per Case):** On the first question of a shared scenario, skim the architecture once and note the **immutable constraints** (`1P` vs. `Bedrock`/`Vertex`/`Foundry`, latency/SLA, `ZDR`, corpus size, and safety boundaries). On questions 2–8 of the same cluster, scan only for the **new delta** instead of re-reading the entire case study.
- 🔍 **Step 2 — Spot the Binding Constraint:** Underline words like **`ZDR`**, **`Bedrock` / `Vertex` / `Foundry`**, **`< 3s` latency**, **`audit trail`**, or **`must never execute`**. One binding constraint usually eliminates 2–3 distractors immediately.
- 🚫 **Step 3 — Apply Red-Flag Elimination:** Cross out any option that uses prompts for security, retries `400` or `enforced_spend_limit_reached`, uses assistant prefill on `4.6+`/`5.x`, or uses `budget_tokens` on `5.x`.
- ✌️ **Step 4 — Verify `Select TWO` Counts:** On multi-response items, double-check that you picked **all required options** and that they complement rather than contradict each other.
- 🔎 **Step 5 — Scan Long Left-Pane Code Snippets by Bug Magnets:** On 20–40 line code blocks, do **not** read line-by-line from `import` down—jump straight to: (1) `Tools -> System -> Messages` & `cache_control` order (`1h` before `5m`, no automatic/explicit TTL clash, pinned `effort`), (2) SSE `break` (`content_block_stop` vs. `message_stop`), `input_json_delta` per `index`, `pause_turn`/`refusal`, and `message_delta.stop_reason`, (3) `output_config.format` (`additionalProperties: false`, nullable fields, `transform_schema()`, `schema_enforcement_failed`, incompatible `citations`), (4) `betas` (`clear_thinking_20251015` first, `compact-2026-01-12` vs. `clear_tool_uses_20250919` + `compact-2026-09-04`), (5) `retrieved_chunks`, `max_tokens` vs. `thinking`, Batch `max_tokens >= 1`, `x-should-retry`, and `count_tokens()` preflight.
- ⚖️ **Step 6 — Read Dense Prose Options by Mechanism Diff:** When `A`–`D` are 3-sentence paragraphs, skip the identical framing clause and compare only the **operative verb + API mechanism** (e.g., *held-out `κ`* vs. *tuning-set agreement*, *`pass^k`* vs. *`pass@k`*, *hook/code check* vs. *system-prompt wording*).

### 🩺 30-Second Symptom → Root Cause → Exam Fix

| Production Symptom in Question | Root Cause | Instant Exam Fix |
|---|---|---|
| **30% of streamed replies render blank** | `break` on `content_block_stop` (`thinking` block `0`) | Consume until **`message_stop`**, then read `message_delta.stop_reason` |
| **`0%` prompt-cache hit rate** | Breakpoint after user query, wrong order, `<` floor, or `effort` toggle | Order **`Tools -> System -> Messages`**, meet the floor (`512`–`4,096`), and pin `effort` |
| **`HTTP 400` on `5.x` upgrade** | `budget_tokens`, `temperature`, assistant prefill, or `format` with `citations` | Use **`adaptive`** thinking with `effort`, drop prefill and `temp`, and split Citations into 2 steps |
| **Agent loops or forgets filter at turn 16** | Raw logs polluting main context and generic tool errors | Use **subagent isolation**, structured recovery errors, and a `max_turns` cap |
| **Model invents fake PO or Tax ID** | Required non-null `"string"` in JSON schema | Make the field nullable (**`["string", "null"]`**) and add an `"other"` or `"unclear"` enum |
| **Empty thinking blocks with high output bill** | Thinking display omitted while thinking tokens still bill as output | Set `thinking.display="summarized"` to inspect, or lower `effort` |
| **Model upgrade, parameter change, or `404` retired model** | Aggregate mean hides cohort drift or `400` legacy params remain | Pin active dated snapshot, clean `budget_tokens`/`temp`, and gate on **golden + per-slice evals** |
| **`settings.json` model pin ignored or `@file` bypasses hook** | Exported `ANTHROPIC_MODEL` overrides config, and `@file` makes no tool call | Unset `ANTHROPIC_MODEL` (also beats **WIF**!), and enforce file access via permissions or a **`Bash`-only** OS sandbox |
| **CI exits `0` with missing MCP tools / denials / ignored plugin patch** | Missing `"type": "http"` (`url_missing_type`), silent denials, or bare `v2.1.6` tag | Add `"type": "http"` + assert `mcp_server_errors == []` & `permission_denials == []`; use `--bare` or `--setting-sources user`; tag `<plugin-name>--v<version>` |
| **`stdio` MCP JSON parse crash / `history[-N:]` `HTTP 400`** | `print()` to `stdout` or slicing mid-tool-pair | Log to `stderr`; trim message history on a **complete turn boundary** |
| **Markdown image leak / `claude.ai/code` missing `~/.claude/`** | `sanitizeHtml` doesn't block `![](url)`; cloud starts from fresh clone | Restrict **`imageSources` / CSP `img-src`**; use cloud env **setup script** + **`claude --teleport`** for handoff |
| **High-effort `5.5` judge truncates or silent tool hangs** | `claude-sonnet-5-5` defaults to `"high"` effort; tool returns `"{}"` | Set judge **`max_tokens=16000`**; inspect imbalanced failure catch rate and `is_error: true` on timeouts |
| **Unexpected cache misses past 20 blocks or multi-user leak** | `20`-block cache lookback limit; `continue_conversation=True` | Place breakpoints within `20` blocks; pass explicit **`resume=session_id`** per user |

---

## 🧾 6. Code, Response & CLI Syntax Check (External Reference)

To avoid duplicating code blocks here, do your final 2-minute syntax scan in:
- [CCDV-F-One-Doc-Master-Notes.md](./CCDV-F-One-Doc-Master-Notes.md) (consolidated domain mechanics + [Printable PDF](./CCDV-F-Pre-Exam-Refresher-Printable.pdf))
- [Quick-Reference.md — Section 9](../Cheat-Sheets/Quick-Reference.md#-9-high-yield-code-response--cli-patterns-d1d8) (compact 1-page code & flag snippets)
