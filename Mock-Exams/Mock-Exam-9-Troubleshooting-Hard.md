# 📝 `CCDV-F` Mock Exam 9 — Dec 2026 Lengthy Troubleshooting & Bug-Fix Sprint (35 Items · 60 Minutes)

**Target Blueprint:** `CCDV-F v1.1` (Effective Dec 7, 2026) · **Time Limit:** **60 minutes** (~1.71 minutes per item, matching the 70-item / 120-minute live exam pace) · **Passing Benchmark:** **>= 25 / 35 items** (`>= 720` scaled equivalent via `score_mock_exam()` in [cert_diagnostics.py](../cert_diagnostics.py))

> 🎯 **Why This Sprint Exists:** Post-December 7, 2026 test-takers report two major shifts on `CCDV-F v1.1`: (1) **lengthy, constraint-heavy production scenarios** where the core question is buried at the end, and (2) a strong emphasis on **diagnosing and fixing broken systems** (traces, configs, hooks, caches, and API integrations) rather than greenfield design. Practice **Read Backwards / Constraint-First** triage: read the final question line first, underline the binding constraint, then scan the trace or config for the root cause. All **`Select TWO`** items use **5 options (`A`–`E`)**.

**Item Distribution (`35` Items Weighted to `v1.1`, including 4 `Select TWO` items):**
- **D1 Agents & Workflows (17%):** `M01`–`M06` (6 items)
- **D2 Applications & Integration (20%):** `M07`–`M13` (7 items)
- **D3 Claude Code (8%):** `M14`–`M16` (3 items)
- **D4 Eval, Testing & Debugging (10%):** `M17`–`M19` (3 items)
- **D5 Model Selection & Optimization (12%):** `M20`–`M23` (4 items)
- **D6 Prompt & Context Engineering (15%):** `M24`–`M28` (5 items)
- **D7 Security & Safety (8%):** `M29`–`M31` (3 items)
- **D8 Tools & MCP (10%):** `M32`–`M35` (4 items)

---

## Exam Questions (`M01`–`M35`)

### Domain 1: Agents and Workflows (`M01`–`M06`)

**M01 (D1).** Your team deployed a `claude-agent-sdk` customer-onboarding agent that reads a `CLAUDE.md` file in the repository root and enforces a `PreToolUse` hook defined in `.claude/settings.json` to block writes outside `/workspaces/output`. In local developer runs, both the `CLAUDE.md` conventions and the hook execute as expected. In production on Kubernetes, however, logs show the agent ignoring `CLAUDE.md` and bypassing the `.claude/settings.json` hook entirely. Inspecting the service code reveals `ClaudeAgentOptions(setting_sources=["user"], permission_mode="acceptEdits")` was added so the container's service-account preferences load. Which fix restores the repository's conventions and hook enforcement?
- A. Copy the contents of `./CLAUDE.md` into the `system` prompt string and list the hook script inside `allowed_tools`.
- B. Add `"project"` to `setting_sources` (for example, `setting_sources=["user", "project"]`) in `ClaudeAgentOptions`.
- C. Switch `permission_mode` from `"acceptEdits"` to `"dontAsk"` so the container reads `.claude/settings.json`.
- D. Move `.claude/settings.json` into `~/.claude/settings.local.json` inside the container image.

**M02 (D1).** A custom Python agent harness using client-side tools only calls `client.messages.create()` in a `while True` loop until `assistant_text` contains the sentinel string `"DONE_PROCESSING"`. During an incident review, you inspect a runaway session that burned `$42` over 350 turns. At turn 6, the trace shows `stop_reason: "end_turn"` with text `"All four quarterly ledgers are reconciled and saved to Postgres."` Because `"DONE_PROCESSING"` was absent, the harness appended a user message `"Continue"` and looped 344 more times. Which fix addresses the root cause?
- A. Instruct the model in `system` to always end its final sentence with `"DONE_PROCESSING"` in uppercase.
- B. Move the reconciliation into a subagent and check only whether the subagent's final string contains `"DONE_PROCESSING"`.
- C. Drive loop continuation strictly from `stop_reason == "tool_use"`, exit cleanly on `"end_turn"`, and enforce a `max_turns` cap.
- D. Compact the conversation history every 10 turns and repeat the `"DONE_PROCESSING"` instruction inside the compaction summary.

**M03 (D1).** A four-person platform team is building an asynchronous `30`-minute dependency-upgrade agent that must run `npm test` and `pip install` against an internal PyPI mirror and Git server reachable only inside the company's private VPC. The team explicitly does not want to build, scale, or operate its own agent loop infrastructure. Which runtime choice satisfies both constraints?
- A. Claude Managed Agents (`managed-agents-2026-04-01`) with a self-hosted sandbox environment inside the private VPC.
- B. Claude Managed Agents with the default Anthropic-hosted cloud sandbox and private Git SSH keys passed per session.
- C. A custom Python agent loop written directly against the Messages API and deployed on internal EC2 instances.
- D. `claude-agent-sdk` executed manually from each engineer's laptop over the corporate VPN.

**M04 (D1).** *(Select TWO)* A `claude-agent-sdk` financial-audit application defines a subagent named `ledger-verifier` with `description="Helps with ledgers"` and `tools=["Read", "Bash"]`. Production traces show two persistent defects: (1) the parent orchestrator almost never delegates ledger checks to `ledger-verifier`, handling them inline instead, and (2) whenever it does delegate, `ledger-verifier` immediately asks which fiscal quarter and account IDs to check even though the parent and user settled those details three turns earlier. Which **two** changes fix both defects?
- A. Omit the `tools` parameter from `AgentDefinition` so `ledger-verifier` inherits the parent's full conversation history.
- B. Rewrite `description` to state specifically what `ledger-verifier` audits and the exact trigger conditions for delegating to it.
- C. Raise `ledger-verifier`'s `max_turns` from `8` to `25` so it can search the workspace to rediscover the quarter and accounts.
- D. Have the parent orchestrator pass the agreed fiscal quarter, account IDs, and constraints explicitly in the delegation prompt.
- E. Add `"Remember earlier user decisions"` to `ledger-verifier`'s system prompt.

**M05 (D1).** A refactoring agent built on `claude-agent-sdk` is given a rule in its initial user prompt: *"Never modify any file under `/migrations`."* For the first `90` minutes of a long session, the agent respects the rule. Immediately after a `compact_boundary` event appears in the message stream, the agent edits `/migrations/0042_drop_index.sql`. No code or permissions changed mid-run. What caused the regression and what is the durable fix?
- A. The context window overflowed and dropped the oldest message; raise the compaction threshold so compaction runs later.
- B. Compaction summarized away the early user-prompt rule; place standing conventions in project-root `CLAUDE.md` (reloaded after compaction) and enforce the hard `/migrations` ban with a `PreToolUse` hook (`on_failure="block"`).
- C. Model attention degraded over long sessions; inject the `/migrations` rule into a synthetic user message every 10 turns.
- D. The `Edit` tool description lacks path examples; add `"/migrations"` to the `Edit` tool's docstring.

**M06 (D1).** An enterprise treasury agent registers a `PreToolUse` hook on `wire_funds` that queries an internal compliance microservice and returns `permissionDecision: "deny"` when a transfer exceeds daily limits. During a brief microservice outage, the HTTP call inside the hook timed out, the Python callback raised `httpx.ReadTimeout`, and two unapproved wire transfers executed. Which change closes this fail-open vulnerability?
- A. Catch timeouts and exceptions inside the hook callback to return `permissionDecision: "deny"`, and set `on_failure="block"` on the `HookMatcher`.
- B. Add a `PostToolUse` hook that queries the compliance service after `wire_funds` completes and pages the on-call engineer on violations.
- C. Increase the HTTP timeout inside the hook callback from `5` seconds to `90` seconds with `5` automatic retries.
- D. Copy the daily compliance limits into the agent's `system` prompt as a fallback whenever the compliance service is down.

---

### Domain 2: Applications and Integration (`M07`–`M13`)

**M07 (D2).** A customer-portal backend allows logged-in users to upload PDFs through a server endpoint that calls the Anthropic Files API (GA `client.files.upload()`; legacy beta `files-api-2025-04-14`) and returns `file_id` to the browser. When the user asks a question, the browser submits `{ "file_id": "file_abc...", "question": "..." }` back to the `/ask` endpoint, which passes that `file_id` directly into a `document` block. During a security review, a tester swaps `file_id` in the browser payload to another customer's `file_id` from the same workspace and successfully queries their confidential contract. Which architectural fix eliminates this cross-tenant leak?
- A. Encrypt the `file_id` string in the browser using Base64 before sending it back to `/ask`.
- B. Store an internal document UUID per authenticated user session on the server, map it to `file_id` server-side after ownership verification, and never accept raw `file_id` values from the client.
- C. Add a `system` prompt instruction telling Claude to answer only if the user's email matches the name inside the PDF.
- D. Switch from `file_id` references to passing the `40 MB` PDF as inline base64 from the browser on every `/ask` call.

**M08 (D2).** A Python microservice calls the Messages API with `stream=True` and `thinking={"type": "adaptive"}` to generate compliance memos. An on-call engineer reports that `25%` of responses arrive in the UI with zero visible text even though `usage.output_tokens` is over `1,200`. Inspecting the SSE parser shows it breaks out of the event loop on the first `content_block_stop` event and ignores `message_delta`. Which fix resolves the truncated output?
- A. Set `max_tokens=128000` while continuing to break on the first `content_block_stop` event.
- B. Buffer all `content_block_delta` events until `message_stop`, and inspect `message_delta.delta.stop_reason` to confirm completion.
- C. Parse `stop_reason` from `message_start` and exit the loop as soon as `ping` arrives.
- D. Disable `stream=True` and retry any response whose text length is zero.

**M09 (D2).** A legal-research application uses the Messages API with Anthropic's server-side `web_search` tool. For narrow queries, the loop finishes in one turn with `stop_reason == "end_turn"`. For broad regulatory queries, responses stop abruptly mid-research with `stop_reason == "pause_turn"`, and the application treats any non-`"tool_use"` stop reason as final, returning an incomplete answer to the user. How should the loop handle `pause_turn`?
- A. Append a new `user` message saying `"Please finish the remaining searches"` and resend.
- B. Append the assistant response content unchanged as an `assistant` message and send the request again with the same `tools` configuration.
- C. Execute the remaining web searches in local Python code and return `tool_result` blocks for each query.
- D. Raise `max_tokens` to `64000` and resend the original user message without the partial assistant response.

**M10 (D2).** *(Select TWO)* A claims-triage service logs every `HTTP 200` from `client.messages.create()` as a completed decision. A post-incident audit uncovers two recurring bugs: (1) when `stop_reason == "refusal"`, the wrapper retries the identical payload five times against the same model, and (2) when `stop_reason == "max_tokens"` with a trailing `tool_use` block, the wrapper executes the tool using whatever partial JSON arrived. Which **two** changes fix both bugs?
- A. On `refusal`, wait for the `Retry-After` header interval and resend the identical request to the same model.
- B. On `refusal`, stop retrying the identical request and route the claim to a fallback model or human reviewer.
- C. On `max_tokens` with a trailing `tool_use` block, discard the incomplete tool call and retry with a higher `max_tokens`.
- D. On `max_tokens`, execute the `tool_use` block whenever `json.loads()` succeeds on the truncated input, and retry otherwise.
- E. On either `stop_reason`, trim the oldest user messages from history and resend the identical payload.

**M11 (D2).** A developer runs Claude Code locally on a repository whose `.claude/settings.json` pins `model` to `claude-sonnet-5-5`. Every time she launches `claude` in her terminal, `/model` reports `claude-haiku-5-5` instead, even though `.claude/settings.local.json` does not exist and `~/.claude/settings.json` sets no model. Running `env` in her shell shows `ANTHROPIC_MODEL=claude-haiku-5-5` exported in her shell profile. What explains this and how should she fix it?
- A. User-level `~/.claude/CLAUDE.md` overrides `.claude/settings.json`; add the Sonnet pin to `~/.claude/CLAUDE.md`.
- B. An exported `ANTHROPIC_MODEL` environment variable takes precedence over `settings.json`; unset `ANTHROPIC_MODEL` (and remove it from the shell profile).
- C. `settings.json` model pins apply only in headless `-p` mode; pass `--model` on every interactive launch.
- D. The repository's `.claude/settings.json` is ignored because `CLAUDE.md` did not list the model ID.

**M12 (D2).** An enterprise document-intake pipeline uploads customer files through the Files API and passes every `file_id` inside a `"type": "document"` block. PDFs succeed, while `.docx` contracts and `.csv` transaction exports fail with `HTTP 400 invalid file type`. Analysts need Claude to read the `.docx` contract clauses and compute exact sums and averages across the `.csv` exports. Which fix handles both formats properly?
- A. Pre-extract or convert `.docx` files to plain text or PDF for `document` blocks, and pass `.csv` files in a `container_upload` block with code execution enabled.
- B. Paste `.csv` rows as inline Markdown in the prompt and send `.docx` files unchanged inside `"type": "document"` blocks.
- C. Convert both `.docx` and `.csv` files to PNG images and send them in `"type": "image"` blocks so Claude can read the tables visually.
- D. Retry the `400` requests with exponential backoff until the Files API finishes indexing the `.docx` and `.csv` MIME types.

**M13 (D2).** A publishing backend streams long book-chapter drafts using a raw SSE client. During peak traffic, several streams emit `HTTP 200`, deliver `400` tokens of text, and then emit an SSE `event: error` containing `overloaded_error`. Because the retry wrapper inspects only the initial HTTP status code, it treats the stream as successful and saves truncated chapters to the database. Which fix aligns with Anthropic's streaming error semantics?
- A. Treat any mid-stream `event: error` as a failed request even after `HTTP 200`, discard the partial buffer, and retry with jittered backoff.
- B. Increase the HTTP client's `read` timeout so the SSE connection stays open until Anthropic resumes the stream.
- C. Save the `400` partial tokens, start a second non-streaming request with `"Continue from here"`, and concatenate the two strings.
- D. Close the SSE connection cleanly on `event: error` and mark the partial chapter as complete.

---

### Domain 3: Claude Code (`M14`–`M16`)

**M14 (D3).** A platform team runs a two-step Claude Code pipeline on a shared GitHub Actions runner where concurrent jobs share the same workspace checkout directory. Step 1 runs `claude -p "Analyze failing tests" --output-format json`. After a separate unit-test gate runs, Step 2 must resume Step 1's exact conversation context to apply the fix. Today Step 2 runs `claude -p "Apply the fix" --continue` and frequently picks up a different job's conversation. Which change makes Step 2 reliable?
- A. Parse `session_id` from Step 1's JSON output and pass `--resume <session_id>` to Step 2.
- B. Combine both steps into a single `claude -p` call and skip the intermediate unit-test gate.
- C. Write Step 1's plain-text summary to `notes.md` and pass `--continue` with `notes.md` in Step 2.
- D. Pass `--fork-session` without a session ID so Step 2 isolates itself from concurrent jobs.

**M15 (D3).** A monorepo has `45` TypeScript packages and a `380`-line root `CLAUDE.md` where `140` lines cover Jest/Vitest mocking conventions that matter only when editing `**/*.test.ts` files. Engineers want those `140` lines automatically loaded whenever Claude touches a `.test.ts` file and kept out of context for all other work, without requiring engineers to invoke a slash command. Which mechanism fits best?
- A. Move the `140` lines into a `.claude/rules/testing.md` file with `paths: ["**/*.test.ts"]` YAML frontmatter.
- B. Copy the `140` lines into `45` separate `CLAUDE.md` files, one inside each package root.
- C. Add a `PreToolUse` hook on `Edit` that prints all `140` lines to `stdout` on every file edit.
- D. Move the `140` lines into a `SKILL.md` with `disable-model-invocation: true`.

**M16 (D3).** An engineering team uses a custom `release-notes` skill from an internal marketplace plugin enabled in `.claude/settings.json`. Every developer installed the plugin locally, so it works on laptops. However, the nightly CI job runs `claude -p "/my-org:release-notes"` on a fresh ephemeral container and fails because the skill is not found. Separately, the team wants to ensure no engineer can trigger a separate `prod-deploy` skill automatically via Claude's model routing—only via explicit slash command. Which combination solves both issues?
- A. Register the marketplace and run `claude plugin install` at project scope in the CI setup step, and set `disable-model-invocation: true` in `prod-deploy`'s `SKILL.md` frontmatter.
- B. Paste both skills into `./CLAUDE.md` and add `--allowedTools "Skill"` to the CI command.
- C. Copy `~/.claude/skills/` from a developer laptop into the CI Dockerfile and set `permission_mode="dontAsk"` on `prod-deploy`.
- D. Pre-approve `/my-org:release-notes` in `.claude/settings.local.json` and add `"Ask before running"` to `prod-deploy`'s description.

---

### Domain 4: Eval, Testing, and Debugging (`M17`–`M19`)

**M17 (D4).** You built an LLM-as-judge to gate summary quality in CI. You tuned the rubric against `60` human-labeled examples until judge-to-human agreement reached `95%` (`57 / 60`). After enabling the judge as a deployment gate, a spot check of `200` newly labeled production summaries shows only `70%` agreement (`κ = 0.38`). What is the diagnosis and next step?
- A. The rubric was overfit to the `60` tuning examples; recalibrate and measure `κ` on a fresh held-out golden set before gating releases.
- B. The `200`-item spot check is too small to be statistically significant; collect `2,000` more labels before changing anything.
- C. The judge is noisy; run the same judge `5` times per summary on the original `60` examples and take a majority vote.
- D. Drop the `200` production summaries as out-of-distribution and re-verify `95%` agreement on the original `60` examples.

**M18 (D4).** An invoice-extraction pipeline records `total = 1.0` in PostgreSQL for large invoices. Inspecting a failing trace shows:
- Model output: `{"total": "1,450.00", "currency": "USD"}`
- Stored record: `total = 1.0, currency = "USD"`
Where did the failure originate, and which fix addresses the root cause?
- A. Model output format drift; add `"Never use commas in numbers"` to the system prompt.
- B. Integration-layer parsing defect; fix the application parser (stripping commas or parsing locale strings) and enforce a numeric type in the structured-output schema.
- C. Database column rounding; widen the PostgreSQL `NUMERIC` column precision.
- D. Model hallucination; ask the model to double-check all invoice totals against the PDF.

**M19 (D4).** *(Select TWO)* You compressed a verbose customer-support system prompt by `35%` to save input tokens. Before shipping, you must verify that flight-rebooking accuracy has not regressed. Outputs vary across runs, and last quarter two production outages involved midnight-crossing itinerary changes. Which **two** practices belong in the release evaluation?
- A. Run both the old and new prompts across `k = 5` trials on the same golden set and compare per-slice `pass^5` / pass rates.
- B. Ask Claude Opus to read both system prompts side by side and certify whether the shorter prompt preserves all rules.
- C. Run each prompt once on `8` happy-path examples and inspect the responses manually.
- D. Add the two midnight-crossing incident scenarios to the regression suite as mandatory must-pass cases.
- E. Ship the shorter prompt to `5%` of live customers and compare support-ticket volume after two weeks.

---

### Domain 5: Model Selection and Optimization (`M20`–`M23`)

**M20 (D5).** A contract-review endpoint runs `claude-sonnet-5-5` with `thinking={"type": "adaptive"}` and `output_config={"effort": "high"}`, with `max_tokens=2000`. On complex contracts, responses return `stop_reason == "max_tokens"` with only one sentence of visible text, while `usage.output_tokens` is `1,998`. Additionally, when debugging a different endpoint where thinking blocks appear completely empty (`thinking: ""`) despite high `output_tokens` bills, engineers cannot see why the model reasoned as it did. What explains both behaviors?
- A. `max_tokens` caps thinking and visible text combined (raise `max_tokens`), and setting `thinking={"type": "adaptive", "display": "summarized"}` surfaces reasoning summaries when display is omitted.
- B. `effort="high"` imposes a strict `2,000`-token thinking budget; switch to `effort="max"` and lower `temperature=0.0`.
- C. The input context window is full; shorten the contract text and add `cache_control` to the `text` block.
- D. `stop_reason == "max_tokens"` indicates a safety refusal on complex contracts; route them to a fallback model.

**M21 (D5).** A field-inspection agent sends a `24,000`-token static system prompt plus growing conversation history, placing one `cache_control` breakpoint at the end of `system` and one on the last message block. Each turn triggers a physical-site tool call that takes `6` to `9` minutes to return. Billing logs show `cache_creation_input_tokens` covering the full prompt on every turn and near-zero `cache_read_input_tokens`. Which change enables cache reads across turns?
- A. Switch the cache breakpoints from the default `5`-minute TTL to the `1`-hour TTL (`ttl: "1h"`).
- B. Add two more `cache_control` breakpoints spaced evenly inside the conversation history.
- C. Move the `system` breakpoint to the end of the `tools` array while keeping the `5`-minute TTL.
- D. Remove the breakpoint on the last message block and cache only the `24,000`-token system prompt.

**M22 (D5).** An enterprise support router handles `2,000,000` requests/day with a strict `600 ms` latency SLA and a `95%` accuracy requirement on the golden set. Benchmarks show:
- `Haiku` tier: `96.1%` accuracy · `270 ms` p95 latency · `1x` cost
- `Sonnet` tier: `97.1%` accuracy · `510 ms` p95 latency · `3x` cost
- `Opus` tier: `97.3%` accuracy · `1,400 ms` p95 latency · `15x` cost
Which model selection is justified by the binding constraints?
- A. `Sonnet` tier, because it stays under `600 ms` and provides `+1.0%` extra accuracy.
- B. `Haiku` tier, because it satisfies both the `>= 95%` accuracy bar and the `<= 600 ms` latency SLA at `1/3` the cost.
- C. `Opus` tier with `effort="low"`, assuming lower effort will bring latency below `600 ms`.
- D. `Sonnet` tier as primary with `Haiku` as a rate-limit fallback.

**M23 (D5).** A pharmacy prescription-extraction endpoint pulls `6` fields per request. Usage averages `1,100` input tokens and `2,600` output tokens (mostly thinking tokens), where output tokens cost `5x` input tokens. The endpoint currently runs with `effort="high"` and instructs Claude to write a two-paragraph prose explanation before the `6` fields. Users wait interactively for each result. Which two-part optimization targets the dominant cost driver without breaking the live SLA?
- A. Lower `output_config.effort` for this simple extraction task and use `output_config.format` to return only the `6` structured fields without prose.
- B. Add a `cache_control` breakpoint at the end of the `1,100`-token prompt and submit requests to the Message Batches API.
- C. Lower `max_tokens` to `400` while keeping `effort="high"` and the prose explanation.
- D. Upgrade to `Opus` at `effort="max"` so the model extracts the `6` fields in fewer output tokens.

---

### Domain 6: Prompt and Context Engineering (`M24`–`M28`)

**M24 (D6).** A compliance assistant must answer questions from three uploaded policy PDFs, return exact verifiable citations for every claim, and explicitly state when the PDFs do not contain the answer. A developer enables `citations={"enabled": True}` on all three `document` blocks AND sets `output_config={"format": {"type": "json_schema", ...}}` in the same request. The API immediately returns `HTTP 400`. Which request design meets all requirements?
- A. Run Step 1 with `citations={"enabled": True}` on all three documents (and an explicit `"not found"` instruction) without `output_config.format`, then optionally extract JSON in Step 2.
- B. Enable `citations` on only one of the three PDFs so `output_config.format` can run on the remaining two.
- C. Disable `citations` on all documents and add a `quote` string field inside the JSON schema for the model to copy text into.
- D. Retry the `HTTP 400` request with exponential backoff and `strict: true` on the schema.

**M25 (D6).** *(Select TWO)* A legal UI highlights cited passages returned by the Citations API. Engineers notice two bugs: (1) PDF highlights are off by one page on the end bound because the UI treats `end_page_number` as inclusive, and (2) plain-text `char_location` citations span entire `4,000`-character paragraphs instead of individual sentences. Which **two** fixes resolve both issues?
- A. Treat `end_page_number` (and `end_char_index`) as **exclusive** end bounds when slicing or highlighting ranges.
- B. Split long plain-text sources into smaller `document` text blocks so citations pinpoint finer-grained passages.
- C. Subtract `1` from `start_page_number` because PDF page citations are `0`-indexed.
- D. Combine `citations={"enabled": True}` with `output_config.format` to force sentence-level citation offsets.
- E. Switch plain-text documents to base64 PNG images so `page_location` returns pixel bounding boxes.

**M26 (D6).** A purchasing agent uses `output_config.format` with a JSON schema declaring `quantity` as `integer` and `delivery_date` as `string`. Every response parses cleanly as JSON, yet the warehouse API recently received an order with `quantity: -4` and `delivery_date: "2018-05-01"`. A teammate proposes adding `"minimum": 1` to the schema and closing the ticket. What should you do instead?
- A. Validate business invariants (`quantity >= 1` and future `delivery_date`) in application code after JSON parsing, rejecting or retrying invalid orders.
- B. Rely solely on `"minimum": 1` and `"format": "date"` in the JSON schema to enforce positive quantities and future dates.
- C. Add `"Quantities must always be positive"` to the system prompt and remove `output_config.format`.
- D. Catch `json.loads` errors and substitute `quantity = 1` as a silent default.

**M27 (D6).** A long-running tenancy-advice assistant holds `200`-turn conversations consisting almost entirely of plain-text dialogue with very few tool calls. Early client decisions must remain accurate late in the session. A teammate proposes enabling `clear_tool_uses_20250919` context editing because it worked well on a tool-heavy research agent. What should you recommend instead?
- A. Enable server-side compaction (`compact-2026-09-04` or `compact-2026-01-12` without tool pruning) with custom instructions to preserve client decisions and open questions.
- B. Enable `clear_tool_uses_20250919` anyway, since it automatically summarizes plain-text dialogue turns.
- C. Truncate the oldest `100` messages via sliding window once the prompt reaches `150K` tokens.
- D. Delegate every user turn to a fresh subagent that has no access to prior conversation history.

**M28 (D6).** A sentiment classifier fails `18%` of its regression suite—almost all sarcastic reviews like `"Oh great, another burnt croissant"` mislabeled as `positive`. An engineer added `"CRITICAL: Be 100% accurate!!!"` to the prompt, which changed nothing. Meanwhile, a separate `500`-token handbook Q&A product (`Product A`, updated twice a year) and a `9`-million-token hourly-updated contract archive (`Product B`) need grounding architectures. Which combined plan fixes the classifier and selects the right grounding design?
- A. Define how sarcasm should be labeled with a few diverse examples (keeping failing cases in the regression set), cache `Product A` in full context, and use Hybrid RAG for `Product B`.
- B. Add `50` ordinary positive/negative examples to the classifier, remove the failing sarcastic cases from the regression set, and put `Product B` summaries in full context.
- C. Repeat `"CRITICAL"` at the top and bottom of the classifier prompt, build a vector DB for `Product A`, and rebuild `Product B`'s index once a week.
- D. Lower `temperature=0.0` on the classifier and fine-tune a custom model on `Product B`'s hourly contracts.

---

### Domain 7: Security and Safety (`M29`–`M31`)

**M29 (D7).** An unattended CI build agent runs in a container with `permission_mode="bypassPermissions"`. To prevent production incidents, the team added a `can_use_tool` callback in Python that rejects any `Bash` command matching `git push ... main`. Last week, the agent still pushed directly to `main`. Why did the safeguard fail and what enforces the block reliably?
- A. Under `bypassPermissions`, most tool calls are approved before `can_use_tool` is consulted; move the `git push` block into a `PreToolUse` hook (`on_failure="block"`).
- B. `allowed_tools=["Bash"]` overrode `can_use_tool`; remove `Bash` from `allowed_tools`.
- C. The callback matched only `git push origin main`; widen the regex inside `can_use_tool`.
- D. `can_use_tool` runs only in interactive CLI sessions; add `"Never push to main"` to `CLAUDE.md`.

**M30 (D7).** A developer configures a `PreToolUse` hook in `.claude/settings.json` to audit and block reads of `.env.production` via the `Read` tool. During a test, she types `@.env.production` in her Claude Code prompt and Claude immediately summarizes the secrets inside the file, with zero entries in the `PreToolUse` hook log. Why did the hook miss it?
- A. `@filename` mentions inject file contents directly into the prompt context without making a tool call, so `PreToolUse` tool hooks never see them; enforce secret exclusion via permissions/ignore rules and never keep raw secrets in reachable workspace files.
- B. `PreToolUse` hooks only inspect `Bash` commands and never fire on `Read` tool calls.
- C. The hook returned exit code `1` instead of `2`, which suppresses logging.
- D. `@filename` mentions are processed by `PostToolUse` rather than `PreToolUse`.

**M31 (D7).** Mobile iOS and Android apps currently embed a production `ANTHROPIC_API_KEY` inside the app binary (shared across dev, staging, and prod). Last month saw `35M` unattributed tokens, and revoking the key would break all installed apps until users update. Additionally, security asks you to add an expiration date to an existing legacy console key without rotating it. Which two facts govern your remediation?
- A. Route mobile traffic through a backend proxy that authenticates users and holds per-environment workspace-scoped keys (or `App Attest` on Apple platforms only); API key expiration is set only at creation and cannot be added later, so issue a new expiring key, deploy, then revoke the old one.
- B. Obfuscate the key inside the mobile binary, pin TLS certificates, and edit the existing key's expiration field in the Anthropic Console.
- C. Generate a unique long-lived Console API key on each mobile device's first launch and store it in Keychain.
- D. Keep the embedded production key with a strict monthly spend cap and run `git rm` on the config file.

---

### Domain 8: Tools and MCP (`M32`–`M35`)

**M32 (D8).** A claims agent has an `issue_refund` tool that immediately calls the Stripe/payments API. Company policy requires supervisor approval for refunds over `$200` while smaller refunds should pay out immediately. The tool description says `"Check with a supervisor before issuing refunds over $200"`, yet three `$1,200` refunds paid out last month with no approval. Which change enforces the policy without delaying small refunds?
- A. Enforce the `$200` threshold in the `issue_refund` tool handler (or a `PreToolUse` gate): hold refunds `> $200` as `"pending_approval"` until a supervisor approves, while processing `<= $200` immediately.
- B. Require supervisor approval for all refunds regardless of amount.
- C. Rewrite the tool description in bold capitals with five examples of refunds over `$200`.
- D. Remove `issue_refund` and have the agent draft refund tickets for staff to process manually.

**M33 (D8).** A clinic scheduling agent calls `book_appointment(date="next Tuesday")`. The tool raises `ValueError("Invalid ISO date")`, and the harness catches it and returns `tool_result` with `content="failed"` and `is_error=False`. The agent immediately tells the patient `"The booking system is currently down."` Which fix gives the agent the best chance to recover?
- A. Return `tool_result` with `is_error=True` and an actionable message such as `"Invalid date format. Expected YYYY-MM-DD (e.g., 2026-12-29)."`.
- B. Retry `book_appointment(date="next Tuesday")` three times inside the Python harness before returning `"failed"`.
- C. Return the full Python stack trace inside `tool_result` with `is_error=False`.
- D. Return `is_error=False` with `content="Invalid date"` so the agent does not treat it as an error.

**M34 (D8).** An agent connects to five MCP servers exposing `135` tools total (`46,000` schema tokens per turn). Traces show the agent frequently picking the wrong `search_records` tool among near-duplicates across servers, while a typical task uses only `3` to `5` tools. Which two-part fix reduces both token bloat and wrong tool selection?
- A. Consolidate or remove overlapping tools and namespace remaining names by service, and enable `tool_search` with `defer_loading: true` for rarely used tools.
- B. Force `tool_choice={"type": "tool", "name": "..."}` on every turn using a hardcoded regex router in Python.
- C. Repeat all `135` tool descriptions inside the `system` prompt grouped by server.
- D. Raise `output_config.effort` to `"max"` so the model spends more thinking tokens choosing between duplicates.

**M35 (D8).** A platform team wrapped an internal work-order API as an MCP server that must serve `200` engineers in Claude Code on laptops plus a cloud production agent, with per-caller identity auditability and single-place deployment. It must expose: (1) a read-only work-order schema that host apps attach as context, (2) an action that submits a work order, and (3) a quarterly audit template that engineers select from a menu. Which transport, auth, and primitive mapping fits?
- A. Remote **Streamable HTTP** (`streamable_http_client`) with **OAuth 2.1** authorization; map schema -> **Resource**, submit action -> **Tool**, audit template -> **Prompt**.
- B. Local **`stdio`** server installed on all `200` laptops with one shared env-var token; map all three as **Tools** with `readOnlyHint: true`.
- C. Remote **Streamable HTTP** authenticating callers by source IP address; map schema -> **Prompt**, submit action -> **Tool**, audit template -> **Resource**.
- D. Remote **Streamable HTTP** with one shared static bearer token; map schema -> **Tool**, submit action -> **Prompt**, audit template -> **Resource**.

---

## Answer Key & Rationales

### Domain 1: Agents and Workflows (`M01`–`M06`)

- **M01: B** — D1.2 Agent SDK Construction and Hooks (`setting_sources`)
  - **Domain & Main Topic:** `D1 Agents and Workflows` · Loading project `CLAUDE.md` and `.claude/settings.json` in `claude-agent-sdk`.
  - **Why Correct:** In `claude-agent-sdk`, specifying an explicit `setting_sources` list (such as `["user"]`) replaces the defaults, so `"project"` is omitted and repository `CLAUDE.md` / `.claude/settings.json` hooks are not loaded. Adding `"project"` (`["user", "project"]`) restores both.
  - **Why Other Options Are Incorrect:**
    - **A:** Pasting `CLAUDE.md` into `system` still leaves `.claude/settings.json` hooks unloaded, and `allowed_tools` does not register hooks.
    - **C:** Changing `permission_mode` does not load `"project"` setting sources.
    - **D:** Moving project hooks into user-local `~/.claude/` breaks repository-scoped portability and still fails to load `./CLAUDE.md`.
  - **When to Pick Which (Exam Hint):** Whenever a `claude-agent-sdk` app ignores repo `CLAUDE.md` or `.claude/settings.json`, check `setting_sources` for `"project"`.

- **M02: C** — D1.3 Agent Pattern Diagnosis (Loop Termination)
  - **Domain & Main Topic:** `D1 Agents and Workflows` · `stop_reason`-driven loop termination and `max_turns` bounds.
  - **Why Correct:** Custom agent loops must continue only while `stop_reason == "tool_use"`, exit on `"end_turn"`, and enforce a `max_turns` cap. Relying on a magic sentinel string causes runaway loops when the model finishes naturally without emitting that exact phrase.
  - **Why Other Options Are Incorrect:**
    - **A:** Prompt wording is probabilistic and fails whenever phrasing varies.
    - **B:** Moving the loop into a subagent with the same string-matching check preserves the bug.
    - **D:** Compaction does not fix a broken termination condition that already fired at turn 6.
  - **When to Pick Which (Exam Hint):** Never terminate an agent loop on a magic text sentinel; always branch on `stop_reason` and cap `max_turns`.

- **M03: A** — D1.1 Architecture and Runtime Selection (Managed Agents Self-Hosted Sandbox)
  - **Domain & Main Topic:** `D1 Agents and Workflows` · Managed Agents with self-hosted sandbox vs. cloud sandbox vs. custom loop.
  - **Why Correct:** Claude Managed Agents with a self-hosted sandbox lets Anthropic manage the agent loop while tool execution, files, and network egress stay inside Vantor's private VPC.
  - **Why Other Options Are Incorrect:**
    - **B:** The default Anthropic-hosted cloud sandbox cannot reach private VPC resources.
    - **C:** Building and operating a custom loop violates the team's explicit constraint not to run loop infrastructure.
    - **D:** Manual laptop runs over VPN do not provide an asynchronous managed runtime.
  - **When to Pick Which (Exam Hint):** "No loop ops + private VPC access" = Managed Agents with a **self-hosted sandbox** (on 1P API; use `claude-agent-sdk` on Vertex/Foundry).

- **M04: B, D** — D1.2 / D1.3 Subagent Descriptions and Handoff Context
  - **Domain & Main Topic:** `D1 Agents and Workflows` · Subagent delegation triggers and isolated context handoffs.
  - **Why Correct:** The parent agent decides when to delegate based on the subagent's `description`, and each subagent starts with a fresh context containing only its own system prompt and the delegation prompt passed to it.
  - **Why Other Options Are Incorrect:**
    - **A:** Omitting `tools` inherits tools, not parent conversation history.
    - **C:** Raising `max_turns` does not reveal decisions discussed only in the parent's chat.
    - **E:** A system-prompt reminder cannot access prior parent turns that were never passed.
  - **When to Pick Which (Exam Hint):** Subagents never see parent chat history automatically; fix vague `description`s and pass agreed facts explicitly in the handoff prompt.

- **M05: B** — D1.3 Agent Pattern Diagnosis (Compaction vs. `CLAUDE.md` & Hooks)
  - **Domain & Main Topic:** `D1 Agents and Workflows` · Surviving compaction with `CLAUDE.md` and deterministic `PreToolUse` hooks.
  - **Why Correct:** `compact_boundary` indicates automatic compaction replaced older messages (including the initial user-prompt rule) with a summary. Project-root `CLAUDE.md` is reloaded after compaction, and a `PreToolUse` hook (`on_failure="block"`) deterministically prevents edits under `/migrations`.
  - **Why Other Options Are Incorrect:**
    - **A:** Raising the threshold only delays compaction and does not protect the rule once compaction runs.
    - **C:** Repeating the rule in user turns is noisy and can still be summarized away.
    - **D:** Tool descriptions are advisory and do not explain why the rule held for 90 minutes before `compact_boundary`.
  - **When to Pick Which (Exam Hint):** Rules lost right after `compact_boundary` belong in `CLAUDE.md` (guidance) + `PreToolUse` hooks (hard invariants).

- **M06: A** — D1.2 Agent SDK Construction and Hooks (Fail-Closed Enforcement)
  - **Domain & Main Topic:** `D1 Agents and Workflows` · Fail-closed `PreToolUse` hooks (`on_failure="block"`).
  - **Why Correct:** Hook callbacks fail open by default if they raise an unhandled exception. Catching timeouts to return `"deny"` and setting `on_failure="block"` on `HookMatcher` ensures an outage never permits unapproved transfers.
  - **Why Other Options Are Incorrect:**
    - **B:** `PostToolUse` runs after the money has already moved.
    - **C:** Longer timeouts and retries still fail open when the service stays down.
    - **D:** System-prompt rules are probabilistic, not deterministic enforcement.
  - **When to Pick Which (Exam Hint):** Irreversible actions guarded by external services must always **fail closed** (`deny` on exception + `on_failure="block"`).

---

### Domain 2: Applications and Integration (`M07`–`M13`)

- **M07: B** — D2.2 Application Boundary and Surface Behavior (`file_id` Server Mapping)
  - **Domain & Main Topic:** `D2 Applications and Integration` · Preventing cross-tenant `file_id` IDOR across the application boundary.
  - **Why Correct:** `file_id` is workspace-scoped, not per-user scoped. Never trust a raw `file_id` submitted by a browser; map an authenticated user's internal document ID to its `file_id` server-side after checking ownership.
  - **Why Other Options Are Incorrect:**
    - **A:** Base64 is encoding, not authentication or authorization.
    - **C:** Prompt-based authorization can be bypassed and is not a security boundary.
    - **D:** Re-sending `40 MB` base64 from the browser wastes bandwidth and still fails if authorization isn't checked server-side.
  - **When to Pick Which (Exam Hint):** Never accept raw `file_id`s from untrusted clients; always resolve `user -> doc_id -> file_id` on the server.

- **M08: B** — D2.4 Integration Resilience (SSE Terminal Events)
  - **Domain & Main Topic:** `D2 Applications and Integration` · Handling `content_block_stop` vs. `message_delta` vs. `message_stop`.
  - **Why Correct:** With adaptive thinking enabled, block `0` is a `thinking` block, so breaking on `content_block_stop` exits before any `text` block arrives. Consume events until `message_stop` and read `stop_reason` from `message_delta`.
  - **Why Other Options Are Incorrect:**
    - **A:** Raising `max_tokens` does not stop the parser from exiting on block `0`.
    - **C:** `message_start` does not carry the final `stop_reason`, and `ping` is a keepalive.
    - **D:** Disabling streaming causes timeouts on long memos instead of fixing the SSE loop.
  - **When to Pick Which (Exam Hint):** `content_block_stop` closes one block; **`message_stop`** ends the message.

- **M09: B** — D2.1 Messages API Mechanics (`pause_turn` Server Tool Loop)
  - **Domain & Main Topic:** `D2 Applications and Integration` · Continuing server-side tool loops on `stop_reason == "pause_turn"`.
  - **Why Correct:** `pause_turn` means a server-side tool loop (such as `web_search`) hit its per-turn iteration limit. Continue by appending the assistant content unchanged and resending with the same `tools`.
  - **Why Other Options Are Incorrect:**
    - **A:** Inserting a synthetic user turn breaks the documented `pause_turn` continuation contract.
    - **C:** `web_search` is a server tool executed by Anthropic, not a client tool.
    - **D:** Raising `max_tokens` without sending the partial assistant content restarts from scratch.
  - **When to Pick Which (Exam Hint):** On `pause_turn`, echo the `assistant` content **as-is** with no new `user` message.

- **M10: B, C** — D2.1 / D2.4 Handling `refusal` and `max_tokens` Stop Reasons
  - **Domain & Main Topic:** `D2 Applications and Integration` · Proper handling of `stop_reason` values on `HTTP 200`.
  - **Why Correct:** `refusal` is a deliberate policy stop—retrying the identical request on the same model wastes quota, so route to a fallback model or human. A trailing `tool_use` cut off by `max_tokens` has incomplete arguments and must be discarded and retried with higher `max_tokens`.
  - **Why Other Options Are Incorrect:**
    - **A:** `refusal` is not a `429` rate limit and does not clear after `Retry-After`.
    - **D:** Executing truncated tool arguments causes silent data corruption even if partial JSON happens to parse.
    - **E:** Trimming history does not fix a truncated output cap or a refusal.
  - **When to Pick Which (Exam Hint):** Always check `stop_reason` even on `HTTP 200`; never execute a `tool_use` block when `stop_reason == "max_tokens"`.

- **M11: B** — D2.3 Configuration and SDLC Integration (`ANTHROPIC_MODEL` Env Override)
  - **Domain & Main Topic:** `D2 Applications and Integration` · Environment variable precedence over `settings.json`.
  - **Why Correct:** An exported `ANTHROPIC_MODEL` environment variable overrides `settings.json` model pins in Claude Code. Unsetting it lets `.claude/settings.json` take effect.
  - **Why Other Options Are Incorrect:**
    - **A:** `CLAUDE.md` holds natural-language instructions, not model configuration overrides.
    - **C:** `settings.json` model settings apply in interactive mode too unless overridden by CLI flags or `ANTHROPIC_MODEL`.
    - **D:** `CLAUDE.md` does not control whether `.claude/settings.json` is read.
  - **When to Pick Which (Exam Hint):** If `settings.json` model pins are mysteriously ignored, check for an exported `ANTHROPIC_MODEL` environment variable.

- **M12: A** — D2.4 Integration Resilience (Files API Multi-Format Ingestion)
  - **Domain & Main Topic:** `D2 Applications and Integration` · Matching content blocks (`document` vs. `container_upload`) to file types.
  - **Why Correct:** `document` blocks support PDF and plain text (so `.docx` must be converted first), while `.csv` files for computation belong in a `container_upload` block with code execution enabled.
  - **Why Other Options Are Incorrect:**
    - **B:** Raw `.docx` files in `document` blocks still fail with `HTTP 400`.
    - **C:** Converting large `.csv` tables to PNG forces visual estimation instead of exact arithmetic.
    - **D:** `HTTP 400 invalid file type` is deterministic, not a transient indexing delay.
  - **When to Pick Which (Exam Hint):** PDF/text -> `document`; images -> `image`; `.docx` -> convert first; `.csv` arithmetic -> `container_upload` + code execution.

- **M13: A** — D2.4 Integration Resilience (Mid-Stream SSE Errors)
  - **Domain & Main Topic:** `D2 Applications and Integration` · Treating SSE `event: error` after `HTTP 200` as a retryable failure.
  - **Why Correct:** Streaming responses return `HTTP 200` before tokens flow; a subsequent `event: error` (`overloaded_error`) is a failed request that must be retried with backoff after discarding the partial buffer.
  - **Why Other Options Are Incorrect:**
    - **B:** A terminal `error` event closes the stream; raising `read` timeout does not resume it.
    - **C:** Stitching two independent generations creates seams and repetition.
    - **D:** Saving truncated chapters corrupts production data.
  - **When to Pick Which (Exam Hint):** In SSE streaming, `HTTP 200` does not guarantee success—always check for `event: error`.

---

### Domain 3: Claude Code (`M14`–`M16`)

- **M14: A** — D3.1 Claude Code Operation (`--resume` vs. `--continue` in Shared CI)
  - **Domain & Main Topic:** `D3 Claude Code` · Deterministic session resumption on shared CI checkouts.
  - **Why Correct:** `--continue` picks the most recent session in the directory, which races when multiple CI jobs share a checkout. Extracting `session_id` from `--output-format json` and passing `--resume <session_id>` resumes the exact session.
  - **Why Other Options Are Incorrect:**
    - **B:** Combining steps violates the required intermediate unit-test gate.
    - **C:** `notes.md` loses file-read context and still suffers from `--continue` races.
    - **D:** `--fork-session` without a target ID does not resume Step 1's conversation.
  - **When to Pick Which (Exam Hint):** Single-user terminal = `--continue`; shared CI runner = `--resume <session_id>`.

- **M15: A** — D3.2 Claude Code Customization and Extension (`.claude/rules/` `paths:` Globs)
  - **Domain & Main Topic:** `D3 Claude Code` · Path-scoped rules with glob frontmatter.
  - **Why Correct:** A `.claude/rules/*.md` file with `paths: ["**/*.test.ts"]` loads automatically across all 45 monorepo packages only when Claude reads or edits matching test files.
  - **Why Other Options Are Incorrect:**
    - **B:** Maintaining `45` duplicate `CLAUDE.md` files causes drift and loads for non-test files in each package.
    - **C:** Hooks are for deterministic gating/auditing, not injecting 140 lines of style prose on every edit.
    - **D:** `disable-model-invocation: true` prevents automatic loading and requires an explicit slash command.
  - **When to Pick Which (Exam Hint):** "Auto-load only for matching file paths across packages" = `.claude/rules/*.md` with `paths:` glob.

- **M16: A** — D3.2 Claude Code Customization and Extension (CI Plugins & `disable-model-invocation`)
  - **Domain & Main Topic:** `D3 Claude Code` · Installing marketplace plugins in CI and blocking auto-invocation of risky skills.
  - **Why Correct:** Enabling a plugin in `.claude/settings.json` declares it, but fresh CI runners must register the marketplace and run `claude plugin install` before invoking it. Setting `disable-model-invocation: true` ensures `prod-deploy` runs only when a human types its slash command.
  - **Why Other Options Are Incorrect:**
    - **B:** Pasting skills into `CLAUDE.md` bloats every session and does not provide the namespaced `/my-org:release-notes` command.
    - **C:** Copying `~/.claude/skills/` breaks plugin versioning/namespacing, and `dontAsk` does not stop model auto-invocation.
    - **D:** `.claude/settings.local.json` is gitignored, and description prose cannot reliably prevent model invocation.
  - **When to Pick Which (Exam Hint):** Fresh CI runners need `claude plugin install`; side-effecting skills need `disable-model-invocation: true`.

---

### Domain 4: Eval, Testing, and Debugging (`M17`–`M19`)

- **M17: A** — D4.1 Evaluation Design (Held-Out Judge Calibration)
  - **Domain & Main Topic:** `D4 Eval, Testing, and Debugging` · Avoiding overfitting when calibrating an LLM-as-judge.
  - **Why Correct:** Tuning a rubric on `60` examples until it hits `95%` agreement measures training-set fit, not generalization. Calibrate and verify Cohen's `κ` on a held-out human-labeled set before granting gating authority.
  - **Why Other Options Are Incorrect:**
    - **B:** `200` newly labeled production items with `70%` agreement (`κ = 0.38`) already proves miscalibration.
    - **C:** Majority voting on the same `60` tuning items reduces variance, not systematic rubric bias.
    - **D:** Discarding production spot checks ignores real-world failure.
  - **When to Pick Which (Exam Hint):** Always validate an LLM-as-judge on a **held-out** human-labeled set, never just the tuning examples.

- **M18: B** — D4.2 Failure-Mode Diagnosis (Integration vs. Model Origin)
  - **Domain & Main Topic:** `D4 Eval, Testing, and Debugging` · Isolating integration-layer parsing bugs from model errors.
  - **Why Correct:** The trace shows the model extracted `"1,450.00"` accurately, and the application's parser truncated at the comma to `1.0`. Fix the parser and enforce a numeric type in the schema.
  - **Why Other Options Are Incorrect:**
    - **A:** Blames the model when the model's extracted value matched the invoice.
    - **C:** Database rounding would produce `1450`, not `1.0`.
    - **D:** The model did not hallucinate; it returned `1,450.00`.
  - **When to Pick Which (Exam Hint):** Trace the last point where the data was accurate—if the model output is right and the stored value is wrong, fix the **integration layer**.

- **M19: A, D** — D4.1 Evaluation Design (Multi-Trial Regression & Incident Cases)
  - **Domain & Main Topic:** `D4 Eval, Testing, and Debugging` · Comparing prompts across trials and locking past incidents into regression suites.
  - **Why Correct:** Because outputs are stochastic, compare old and new prompts across multiple trials (`k = 5`) on the same golden set, and add past production incidents (midnight-crossing dates) as mandatory regression cases.
  - **Why Other Options Are Incorrect:**
    - **B:** Asking an LLM to compare prompt text measures opinion, not behavioral pass rates.
    - **C:** Single-run checks on `8` happy-path items miss variance and edge cases.
    - **E:** Testing unverified regressions on live customers risks another outage.
  - **When to Pick Which (Exam Hint):** Regression gates require **multi-trial comparisons** on a golden set plus **past production incidents**.

---

### Domain 5: Model Selection and Optimization (`M20`–`M23`)

- **M20: A** — D5.1 Generation Mechanics and Model Options (`max_tokens` & `thinking.display`)
  - **Domain & Main Topic:** `D5 Model Selection and Optimization` · Shared `max_tokens` cap and `thinking.display="summarized"`.
  - **Why Correct:** `max_tokens` caps thinking tokens and visible text together, so `effort="high"` with `max_tokens=2000` can consume ~2,000 tokens in thinking and leave almost nothing for text. Meanwhile, omitted thinking display still bills thinking tokens as output tokens; setting `display="summarized"` surfaces reasoning summaries for debugging.
  - **Why Other Options Are Incorrect:**
    - **B:** `effort` is soft guidance (not a strict budget), and `temperature=0.0` triggers `HTTP 400` on `5.x` models.
    - **C:** `stop_reason == "max_tokens"` hits the output cap, not the input context window.
    - **D:** Safety refusals return `stop_reason == "refusal"`, not `"max_tokens"`.
  - **When to Pick Which (Exam Hint):** `max_tokens` covers **thinking + text** combined; empty thinking blocks + high output bill = omitted display (`display="summarized"` to inspect).

- **M21: A** — D5.3 Cost Diagnosis and Optimization (`1h` Cache TTL)
  - **Domain & Main Topic:** `D5 Model Selection and Optimization` · Matching cache TTL (`5m` vs. `1h`) to turn inter-arrival time.
  - **Why Correct:** Default cache entries expire after `5` minutes of inactivity. Because tool calls take `6`–`9` minutes, every turn finds an expired cache and pays a write. Switching to the `1`-hour TTL keeps entries alive across `6`–`9` minute tool calls.
  - **Why Other Options Are Incorrect:**
    - **B:** Adding more `cache_control` breakpoints inside conversation history still uses the default `5`-minute TTL, so every entry expires during the `6`–`9` minute tool call.
    - **C:** Moving the `system` breakpoint to the end of `tools` leaves `system` uncached and keeps the `5`-minute TTL, so the cache still expires before the next turn.
    - **D:** Removing the message breakpoint reduces cached prefix coverage while keeping the `5`-minute TTL, so entries still expire during the `6`–`9` minute tool wait.
  - **When to Pick Which (Exam Hint):** Inter-turn gaps `> 5` minutes (`6–9 min`) require **`1`-hour cache TTL** (`ttl: "1h"`).

- **M22: B** — D5.2 Model Tier Selection and Release Planning (Binding Constraints)
  - **Domain & Main Topic:** `D5 Model Selection and Optimization` · Selecting the cheapest tier that satisfies all binding constraints.
  - **Why Correct:** `Haiku` meets both binding constraints (`96.1% >= 95%` accuracy and `270 ms <= 600 ms` latency) at `1/3` the cost of `Sonnet`.
  - **Why Other Options Are Incorrect:**
    - **A:** Pays `3x` cost for accuracy above a bar already met by `Haiku`.
    - **C:** Unmeasured `Opus` at `effort="low"` is speculative and `15x` more expensive.
    - **D:** Defaults to `3x` cost unnecessarily.
  - **When to Pick Which (Exam Hint):** Pick the **least expensive tier** that meets every stated accuracy and latency bar.

- **M23: A** — D5.3 Cost Diagnosis and Optimization (Output-Dominated Cost)
  - **Domain & Main Topic:** `D5 Model Selection and Optimization` · Reducing thinking and prose output tokens when output dominates cost.
  - **Why Correct:** Output tokens (`2,600` at `5x` price) represent ~`92%` of total cost. Lowering `effort` reduces thinking tokens and using `output_config.format` eliminates unnecessary prose explanations while preserving live latency.
  - **Why Other Options Are Incorrect:**
    - **B:** Prompt caching targets the `<8%` input share, and Batch API (`24h`) violates the interactive user SLA.
    - **C:** Capping `max_tokens=400` without lowering `effort` or removing prose truncates responses mid-JSON.
    - **D:** `Opus` at `effort="max"` increases both token price and thinking volume.
  - **When to Pick Which (Exam Hint):** Always compute `input_tokens * 1 + output_tokens * 5`—when output dominates, cut **effort + prose**, not input caching.

---

### Domain 6: Prompt and Context Engineering (`M24`–`M28`)

- **M24: A** — D6.4 Grounding and Source Citation (Citations vs. `output_config.format`)
  - **Domain & Main Topic:** `D6 Prompt and Context Engineering` · Two-step pipeline for Citations API + structured JSON.
  - **Why Correct:** Citations (`citations={"enabled": True}`) cannot be combined with `output_config.format` in a single API call (`HTTP 400`). Run Citations on all documents in Step 1 with explicit `"not found"` instructions, then structure in Step 2 if needed.
  - **Why Other Options Are Incorrect:**
    - **B:** Citations must be enabled on all documents or none, and still cannot coexist with `output_config.format`.
    - **C:** Self-typed quotes in a JSON field are unverified model text, not grounded Citations API offsets.
    - **D:** Retrying an invalid combination always returns `HTTP 400`.
  - **When to Pick Which (Exam Hint):** Never combine `citations` and `output_config.format` in one request.

- **M25: A, B** — D6.4 Grounding and Source Citation (Exclusive End Bounds & Block Granularity)
  - **Domain & Main Topic:** `D6 Prompt and Context Engineering` · Citations exclusive end bounds and smaller text blocks.
  - **Why Correct:** Both `end_page_number` (in `page_location`) and `end_char_index` (in `char_location`) are **exclusive** end bounds. To get finer-grained citations on plain text, split the source into smaller `document` text blocks.
  - **Why Other Options Are Incorrect:**
    - **C:** PDF page numbers are `1`-indexed (only `char_location` is `0`-indexed).
    - **D:** Combining `citations` with `output_config.format` returns `HTTP 400`.
    - **E:** Converting text to PNG images discards exact `char_location` offsets.
  - **When to Pick Which (Exam Hint):** PDF = `1`-indexed pages, exclusive end; Plain text = `0`-indexed chars, exclusive end; smaller text blocks = finer citations.

- **M26: A** — D6.3 Structured Output and Defensive Parsing (Post-Parse Business Validation)
  - **Domain & Main Topic:** `D6 Prompt and Context Engineering` · Validating ranges and dates in application code.
  - **Why Correct:** Structured outputs guarantee JSON syntax and types, not semantic business rules (`minimum` / future-date constraints are not enforced by constrained decoding). Validate ranges and dates in Python after parsing.
  - **Why Other Options Are Incorrect:**
    - **B:** `minimum: 1` and `format: "date"` do not enforce `>= 1` or future-date business logic in constrained decoding.
    - **C:** Dropping `output_config.format` sacrifices guaranteed JSON structure.
    - **D:** Silently substituting `quantity = 1` corrupts orders.
  - **When to Pick Which (Exam Hint):** Schema guarantees **shape/types**; application code must validate **ranges, dates, and business rules**.

- **M27: A** — D6.1 Context Management for Long-Running Sessions (Compaction vs. Tool Pruning)
  - **Domain & Main Topic:** `D6 Prompt and Context Engineering` · Matching context management to plain-dialogue sessions.
  - **Why Correct:** The session is `200` turns of plain dialogue with almost no tool output, so tool-output pruning (`clear_tool_uses_20250919`) removes nothing. Use compaction with custom instructions to preserve early client decisions.
  - **Why Other Options Are Incorrect:**
    - **B:** `clear_tool_uses_20250919` only clears tool results, not dialogue turns.
    - **C:** Sliding-window truncation drops the early client decisions that must be kept.
    - **D:** Isolated subagents cannot access the shared conversation history.
  - **When to Pick Which (Exam Hint):** Tool-heavy bloat -> `clear_tool_uses_20250919`; dialogue-heavy bloat -> **compaction** with preservation instructions.

- **M28: A** — D6.2 / D6.4 Prompt Revision & Grounding Architecture
  - **Domain & Main Topic:** `D6 Prompt and Context Engineering` · Targeted few-shot prompt revision + Full-context vs. Hybrid RAG.
  - **Why Correct:** Concentrated sarcasm failures need explicit labeling rules + a few diverse sarcastic examples while keeping failing cases in the regression set. `Product A` (`<= 80K`, static) belongs in cached full context, while `Product B` (`9M` tokens, hourly updates) requires Hybrid RAG.
  - **Why Other Options Are Incorrect:**
    - **B:** Removing failing cases from the regression set hides future regressions, and `9M` tokens/summaries do not fit `Product B` well.
    - **C:** Repeating `"CRITICAL"` does not teach sarcasm, and a weekly index is stale for hourly updates.
    - **D:** `temperature=0.0` fails on `5.x`, and fine-tuning is wrong for hourly-changing contracts.
  - **When to Pick Which (Exam Hint):** Never delete failing cases from regression sets; cache small static corpora (`<= 80K`), use Hybrid RAG for huge/fresh corpora.

---

### Domain 7: Security and Safety (`M29`–`M31`)

- **M29: A** — D7.2 Deterministic Guardrails and Least Privilege (`bypassPermissions` vs. `PreToolUse`)
  - **Domain & Main Topic:** `D7 Security and Safety` · SDK permission evaluation order.
  - **Why Correct:** Permission checks run in order: `PreToolUse` hooks -> `deny`/`ask` rules -> `permission_mode` -> `allow` rules -> `can_use_tool`. In `bypassPermissions`, calls are approved before `can_use_tool` runs, so hard invariants belong in a `PreToolUse` hook.
  - **Why Other Options Are Incorrect:**
    - **B:** `allowed_tools` does not override `can_use_tool` before `permission_mode` runs.
    - **C:** Widening the regex inside `can_use_tool` still does not run under `bypassPermissions`.
    - **D:** `CLAUDE.md` is advisory prose, not a deterministic lock.
  - **When to Pick Which (Exam Hint):** Under `bypassPermissions`, `PreToolUse` hooks still run and block; `can_use_tool` is bypassed.

- **M30: A** — D7.2 Deterministic Guardrails and Least Privilege (`@` File Mentions vs. Tool Hooks)
  - **Domain & Main Topic:** `D7 Security and Safety` · Why `@filename` mentions bypass `PreToolUse` tool hooks.
  - **Why Correct:** `@filename` injects file contents directly into context without invoking `Read` or any tool call, so `PreToolUse` / `PostToolUse` tool hooks never fire on it. Keep raw secrets out of reachable files and use permission/ignore rules.
  - **Why Other Options Are Incorrect:**
    - **B:** `PreToolUse` hooks do fire on `Read` tool calls—just not on `@` mentions.
    - **C:** Exit code `1` still logs; here zero tool calls occurred.
    - **D:** `PostToolUse` also fires only on tool calls.
  - **When to Pick Which (Exam Hint):** `@filename` makes **no tool call**, so tool hooks never see it.

- **M31: A** — D7.3 API Key and Credential Handling (Server Proxy & Key Expiration)
  - **Domain & Main Topic:** `D7 Security and Safety` · Server-side proxying, workspace keys, and creation-time expiration.
  - **Why Correct:** Never ship API keys in mobile binaries—route through a server-side proxy with per-environment workspace-scoped keys (or `App Attest` on Apple platforms only). Key expiration can only be set at creation and cannot be retrofitted onto an existing key.
  - **Why Other Options Are Incorrect:**
    - **B:** Obfuscated keys in binaries remain extractable, and expiration cannot be added after creation.
    - **C:** Long-lived keys on devices remain extractable and cannot be created dynamically per install safely.
    - **D:** `git rm` leaves keys in Git history, and embedded production keys remain exposed.
  - **When to Pick Which (Exam Hint):** Keys in client apps = **server proxy**; key expiration = **set at creation only** (rotate to add one).

---

### Domain 8: Tools and MCP (`M32`–`M35`)

- **M32: A** — D8.1 Tool Design and Response Shaping (Code-Enforced Approval Gates)
  - **Domain & Main Topic:** `D8 Tools and MCP` · Enforcing irreversible thresholds in tool/hook code.
  - **Why Correct:** Approval thresholds on irreversible actions (`> $200` refunds) belong in deterministic handler or `PreToolUse` code, holding only `> $200` as `"pending_approval"` while letting `<= $200` proceed immediately.
  - **Why Other Options Are Incorrect:**
    - **B:** Violates the requirement that small refunds (`<= $200`) process without delay.
    - **C:** Description prose is probabilistic and already failed.
    - **D:** Removes automation for small refunds unnecessarily.
  - **When to Pick Which (Exam Hint):** Irreversible thresholds = enforce in **handler/hook code**, never in tool descriptions.

- **M33: A** — D8.1 Tool Design and Response Shaping (Actionable `is_error` Recovery)
  - **Domain & Main Topic:** `D8 Tools and MCP` · Returning `is_error=True` with actionable format hints.
  - **Why Correct:** Returning `is_error=True` with the expected format (`YYYY-MM-DD`) tells the model both that the call failed and exactly how to fix its argument on the next turn.
  - **Why Other Options Are Incorrect:**
    - **B:** Retrying the identical invalid argument `"next Tuesday"` fails every time.
    - **C:** Stack traces waste tokens and do not state the expected date format.
    - **D:** Setting `is_error=False` hides the failure signal.
  - **When to Pick Which (Exam Hint):** Validation failure = `is_error=True` + **actionable format hint**; valid `0`-hit search = `is_error=False`.

- **M34: A** — D8.1 Tool Design and Response Shaping (`tool_search` & Namespacing)
  - **Domain & Main Topic:** `D8 Tools and MCP` · Scaling large MCP tool catalogs (`135` tools).
  - **Why Correct:** Removing/consolidating duplicates and prefixing names by service eliminates ambiguity, while `tool_search` with `defer_loading: true` keeps rarely used schemas out of context until needed.
  - **Why Other Options Are Incorrect:**
    - **B:** Hardcoding `tool_choice` defeats agent autonomy and fails on models with thinking enabled (`HTTP 400`).
    - **C:** Repeating `135` descriptions in `system` doubles token bloat without fixing duplicate names.
    - **D:** Higher `effort` wastes reasoning tokens on indistinguishable names.
  - **When to Pick Which (Exam Hint):** `>= 10` tools or `10K` tokens (accuracy drops sharply past `30–50` tools) + duplicates = **consolidate/namespace** + **`tool_search` (`defer_loading: true`)**.

- **M35: A** — D8.2 MCP Server Development and Integration (Transport, Auth & Primitives)
  - **Domain & Main Topic:** `D8 Tools and MCP` · Streamable HTTP + OAuth 2.1 and Tool/Resource/Prompt mapping.
  - **Why Correct:** Shared remote MCP servers for `200` laptops plus a cloud agent use **Streamable HTTP** with **OAuth 2.1** for per-caller identity. Host-attached context = **Resource**, model-called action = **Tool**, user-selected template = **Prompt**.
  - **Why Other Options Are Incorrect:**
    - **B:** `stdio` with a shared token lacks central deployment and per-caller identity.
    - **C:** Source IP fails behind NAT/cloud, and swaps Resource/Prompt.
    - **D:** Shared static bearer token lacks per-caller identity, and swaps all three primitives.
  - **When to Pick Which (Exam Hint):** Shared remote MCP = **Streamable HTTP + OAuth 2.1**; Resource = app context, Tool = model action, Prompt = user template.
