# WORKLOG.md — Progress & Change Log

Record meaningful content updates, blueprint revisions, review findings, and verification results here (newest first).

## 2026-12-26 — Split-Pane Scenario/Code UX + Model/Parameter Upgrade & Retirement Eval Coverage
- Separated scenario prose from question-referenced code in `scripts/build_exam_data.py` (`scenarioProse`, `scenarioCode`, `requiresCode`), updated `docs/` (`index.html`, `app.js`, `styles.css`) so scenario-only questions hide unneeded code while code-required questions show `Scenario + Code` / `Code Only` / `Scenario Only` views cleanly, and added a right-pane `Question Map` minimize/restore button (`− Minimize` / `⊞ Questions`).
- Expanded eval regression coverage for **model upgrades, parameter changes (`effort`, `thinking`, `keep`, schema/prompt edits), and retired-model `HTTP 404` migrations** across `D4-Eval-Testing-and-Debugging.md`, `D5-Model-Selection-and-Optimization.md`, `Artifact-Diagnostics/Diagnostics.md` (`AD25` — `25` cases total), `Cheat-Sheets/`, and `Refreshers/` (regenerated printable `.pdf`), and synced `AD01`–`AD25` across `README.md`, `Coverage-Matrix.md`, `Exam-Blueprint.md`, `LEARNING-ACTION-PLAN.md`, and `SESSION-HANDOFF.md`.

## 2026-12-26 — Phase 4 Enhancement: Split-Pane Broken-Function & JSON Trace Labs (`Notebooks/D1`–`D8`)
- Added a dedicated offline Split-Pane Exam Lab pair (`Markdown` incident + dense JSON trace + `<details>` reference solution, paired with an executable `Code` cell featuring a broken 25–30 line Python pipeline, `SAMPLE_D*_TRACE`, `# TODO` stub, and `TestD*SplitPaneLab` `unittest` verification) right before Part 2 across all 8 practice notebooks (`D1`–`D8`).
- Verified nbformat JSON integrity, Python AST compilation, clean `[TODO]` starter runs, and 100% Reference Solution passes across all 8 split-pane lab suites, rebuilt `docs/wiki-data.js` (`46` pages), and ran full repo tests and link validation.

## 2026-12-26 — Phase 3 Enhancement: `AD17`–`AD24` Diagnostics & `S01`–`S24` Split-Pane Scenario Artifacts
- Expanded `Artifact-Diagnostics/Diagnostics.md` from `16` to `24` diagnostic cases (`AD17`–`AD24`), covering `clear_thinking_20251015` edit order and cache invalidation (`AD17`), non-increasing `1h -> 5m` TTL ordering and automatic/explicit conflicts (`AD18`), `anthropic.transform_schema()` vs. `5.6` `schema_enforcement_failed` (`HTTP 200` billed) (`AD19`), the 5-step SDK permission order (`can_use_tool` skipped under `bypassPermissions`) and `Stop` vs. `PreToolUse` schemas (`AD20`), Batch `max_tokens >= 1`, `x-should-retry: false`, and `pause_turn` replay (`AD21`), unescaped XML quarantine, SSRF `169.254.169.254` IP validation, and `file_id` `IDOR` (`AD22`), clean CI runners requiring `claude plugin install` and `stream-json --verbose` (`AD23`), and comma-unsafe numeric parsing, zero `cited_text` output billing, and held-out swapped-order `κ >= 0.70` calibration (`AD24`).
- Upgraded all 24 scenarios (`S01`–`S24`) in `Scenario-Bank/Scenarios.md` with compact left-pane `Scenario Artifact` code/trace/config snippets and explicit `Cross-Links` to `Domain-Study-Guides/`, `Artifact-Diagnostics/Diagnostics.md` (`AD01`–`AD24`), and `Mock-Exams/`.
- Synced `AD01`–`AD24` (`24` cases) across `README.md`, `Coverage-Matrix.md`, `Exam-Blueprint.md`, `LEARNING-ACTION-PLAN.md`, and `SESSION-HANDOFF.md`, rebuilt `docs/wiki-data.js`, and verified all test suites and repo links.

## 2026-12-26 — Phase 2 Enhancement: Domain Study Guides (`D1`–`D8`) Depth & Split-Pane Drills
- Closed remaining API/SDK and architectural edge-case gaps across all 8 guides: `5`-step SDK permission order (`can_use_tool` vs. `bypassPermissions`) & `ResultMessage.subtype` (`D1`); `x-should-retry`, `pause_turn`/`refusal`, `max_tokens >= 1` Batch validation, `.csv` `container_upload`, `file_id` `IDOR`, and `5.6` `schema_enforcement_failed` (`D2`); `claude plugin install` in clean CI runners, `ANTHROPIC_MODEL`, and `@filename` hook bypass (`D3`); all 6 named `v1.1` failure modes (`inconsistent_output` without `temperature=0` on `4.7+`/`5.x`), comma-unsafe float parsing, held-out `κ >= 0.70`, fresh-instance review, and timed `Mock-Exam-9`–`13` links (`D4`); non-increasing cache TTL ordering (`1h` before `5m` & automatic/explicit `HTTP 400` clash), `count_tokens()` preflight, `thinking.display`, and `5.6` delta (`D5`); `"compact-2026-09-04"` vs. `"compact_20260904"`, `clear_thinking_20251015` ordering/cache rules, `anthropic.transform_schema()`, zero `cited_text` output billing, and `.csv` `container_upload` (`D6`); 5-step permission order, opaque server `file_id` mapping, creation-only key expiration, and Apple `App Attest` boundary (`D7`); and `MCPServer`, `streamable_http_client`, `isError`, `ToolAnnotations`, `tool_search`, and Streamable HTTP security (`D8`).
- Added a standardized `### 8.3 Split-Pane Exam Drills (Bug-Hunt Code + Dense-Prose Option Diff)` section to all 8 guides (`D1`–`D8`), each pairing a 25–35 line multi-bug code walkthrough (`<details>`) with a dense-prose 4-option (`A`–`D`) mechanism-diff elimination drill (`<details>`).
- Rebuilt `docs/wiki-data.js` (`46` pages) and re-verified `tests/` (`33/33`), `Capstone/` (`7/7`), and `scripts/validate_repo.py`.

## 2026-12-26 — Phase 1 Enhancement: Bug Fixes, Late-2026 Spec Sync & Refresher/Matrix Alignment
- Fixed broken `Question-Bank/Questions.md` anchors in `Domain-Study-Guides/D4-Eval-Testing-and-Debugging.md` (pointed `Q15`–`Q17` to `#domain-4-eval-testing-and-debugging-q15q17`), added `betas=["context-management-2025-06-27", "compact-2026-09-04"]` to `AD12` in `Artifact-Diagnostics/Diagnostics.md`, and replaced stale `CERTIFICATION-PREP` paths in `Capstone/README.md`.
- Fixed two notebook contradictions: replaced `compact_20260112` with `compact_20260904` + `clear_thinking_20251015` ordering/cache rules in `Notebooks/D6-Prompt-and-Context-Engineering-Practice.ipynb`, and replaced `"Lower temperature"` guidance in `Notebooks/D4-Eval-Testing-and-Debugging-Practice.ipynb` with dated snapshot + `effort` + label-boundary guidance (`temperature` -> `HTTP 400` on `4.7+`/`5.x`).
- Updated `Exam-Blueprint.md` (`120` min, `720` scaled cut, `Select TWO`, split-pane format, companion links), `Coverage-Matrix.md` (`AD13`–`AD16` and `Mock-Exam-7`–`13` refs), and `LEARNING-ACTION-PLAN.md` (`AD01`–`AD16`, `Mock-Exam-8`–`13`).
- Synced `Cheat-Sheets/Quick-Reference.md`, `Cheat-Sheets/Exam-Distractors-and-Lookalikes.md`, `Refreshers/Pre-Exam-Refresher.md`, `Refreshers/CCDV-F-Complete-Exam-Refresher.md`, and `Refreshers/CCDV-F-Pre-Exam-Refresher-Printable.html` (and regenerated `.pdf`) with `clear_thinking_20251015` order/cache invalidation, `anthropic.transform_schema()`, `schema_enforcement_failed` (`HTTP 200` billed), non-increasing cache TTL ordering (`1h` before `5m`, no automatic/explicit TTL clash), zero `cited_text` output billing, `x-should-retry`, `pause_turn`/`refusal`, `count_tokens()` preflight, and Batch `max_tokens >= 1`.
- Rebuilt `docs/wiki-data.js`, validated `docs/exams-data.json`, and verified `tests/` (`33/33`), `Capstone/` (`7/7`), and `scripts/validate_repo.py`.

## 2026-12-26 — Split-Pane Simulator Mode, Code-Dense Mock 11 & Full-Length Mock 12
- Upgraded `scripts/build_exam_data.py` to extract multi-paragraph Case Studies and fenced code blocks into `caseTitle` and `sharedContext` fields for split-pane rendering.
- Enhanced `docs/` Exam Simulator (`index.html`, `styles.css`, `app.js`, `README.md`) with a Pearson VUE–style sticky Split-Pane layout (left pane: shared scenario, syntax-highlighted code blocks with line numbers, and per-cluster constraint scratchpad; right pane: question stem and options), collapsible Question Map toggle, and a `Core Cluster Drill (D6+D4+D2)` preset.
- Added `Mock-Exams/Mock-Exam-11-Split-Pane-Code-Prose-Hard.md` (35 items / 60 min across 5 code-rich split-pane Case Studies focused on `D6`, `D2`, `D4`, and `D5`), `Mock-Exams/Mock-Exam-12-Full-Length-Split-Pane-Sim.md` (70 items / 120 min across 10 code-rich split-pane Case Studies matching the `v1.1` blueprint distribution), and `Mock-Exams/Mock-Exam-13-Dec-2026-Deep-Scenarios-Hard.md` (35 items / 60 min modeled on post-Dec 10, 2026 near-miss traps, `clear_thinking_20251015`, `transform_schema()`, `schema_enforcement_failed`, `cited_text` accounting, and automatic vs. explicit cache `ttl` rules).
- Updated `D6-Prompt-and-Context-Engineering.md` and `Cheat-Sheets/Exam-Distractors-and-Lookalikes.md` with `clear_thinking_20251015` ordering/cache rules and `anthropic.transform_schema()`.
- Added Section 5 (`14-Day Split-Pane, Long-Code & Core-Domain Intensive Track`) to `LEARNING-ACTION-PLAN.md` and code/option scanning steps to `Refreshers/Pre-Exam-Refresher.md`.
- Updated `tests/test_build_exam_data.py` (`592` total items + split-pane `sharedContext` assertions) and rebuilt `docs/exams-data.json`, `docs/exams-data.js`, and `docs/wiki-data.js`.

## 2026-12-25 — Pedagogical & Exam-Triage Enhancements Across `D1`–`D8`
- Benchmarked `Domain-Study-Guides/D6-Prompt-and-Context-Engineering.md` against an external Domain 6 study summary to identify high-yield pedagogical gaps while preserving `v1.1` Anthropic API/SDK precision.
- Enhanced `D6` with observable context-rot symptoms, concrete weak-vs-better prompt rewrites, a shot-selection table (`Zero-shot`/`One-shot`/`Few-shot`), a 4-layer output guarantee comparison table, and explicit conflicting-source cross-references.
- Applied the standardized **Exam-Day Scenario-to-Action Triage** table (Section 6), **4-Step MCQ Decision Process** (`8.1`), and **Common Mistakes That Cost Marks** (`8.2`) across all 8 Domain Study Guides (`D1`–`D8`), and rebuilt `docs/wiki-data.js`.

## 2026-12-24 — Mermaid Diagram Frontmatter & Study Wiki (`docs/`) Rendering Fix
- Removed invalid/removed top-level `htmlLabels: false` from `config:` YAML frontmatter across all `31` `flowchart` Mermaid blocks in `23` Markdown files (and updated `AGENTS.md` and `ccdvf-authoring` skill docs).
- Fixed script load ordering in `docs/index.html` (`defer` on `app.js` matching `mermaid@11`) so `window.mermaid` is ready before initialization, and added concurrency-guarded per-diagram rendering in `docs/app.js` so one diagram error cannot block others on the same page.
- Rebuilt `docs/wiki-data.js` (`46` pages) via `python scripts/build_wiki_data.py`.

## 2026-12-24 — Post-Dec 10 Shared-Scenario Mock 10, `5.6` Delta & Domain 4/6 Audits
- Audited Domain 4 (`D4`) and Domain 6 (`D6`) study guides, practice sets, and refreshers; enhanced `D4` with `Outcome` vs. `Transcript` grading, `κ < 0.70` remediation, `temperature=0` caveats, `AD15`/`AD16` and Deep Dive links, and expanded `ACL` / `input_json_delta` / `refusal` triage.
- Audited post-Dec 10, 2026 live `CCDV-F` candidate reports (5–8 question shared-scenario clusters, reading-comprehension pacing, close distractors) and Dec 2026 `platform.claude.com` `5.6` release notes (`schema_enforcement_failed`, `thinking-display-titles-2026-12-01`, `resumption-2026-10-08`, `mcp-client-2026-11-21`).
- Updated `Refreshers/Pre-Exam-Refresher.md`, `Cheat-Sheets/Exam-Distractors-and-Lookalikes.md`, `Cheat-Sheets/Quick-Reference.md`, and `D2`/`D6`/`D8` study guides with shared-scenario triage, close-distractor tie-breakers, and version-flagged `5.6` deltas.
- Added `Mock-Exams/Mock-Exam-10-Shared-Scenarios-Hard.md` (35 items across 5 shared-context case studies × 7 questions), added shared Case Study parsing to `scripts/build_exam_data.py` (`452` total items), updated `tests/test_build_exam_data.py`, and rebuilt `docs/`.

## 2026-12-24 — Dec 2026 Troubleshooting Gap Closure & Mock Exam 9
- Audited `CCDV-F` repo against Matthew Purcell's Dec 7, 2026 70-question set, the "36 lines to remember" summary, and post-Dec 10, 2026 live exam feedback (lengthy scenarios, 120-min pacing pressure, and production bug-fixing focus).
- Closed technical gaps in `D2` (`ANTHROPIC_MODEL` env override, server-side `file_id` mapping), `D3` (`ANTHROPIC_MODEL` + `@filename` bypassing tool hooks), `D4` & `D5` (`thinking.display="summarized"` vs omitted billing), `D6` (Citations exclusive end bounds + smaller text blocks), and `D7` (API key expiration set at creation).
- Updated `Cheat-Sheets/Quick-Reference.md`, `Cheat-Sheets/Exam-Distractors-and-Lookalikes.md`, and `Refreshers/Pre-Exam-Refresher.md` with Constraint-First / Read-Backwards pacing and the new troubleshooting traps.
- Added `Mock-Exams/Mock-Exam-9-Troubleshooting-Hard.md` (35 lengthy troubleshooting items weighted to `v1.1`, 60 min), registered `mock-9` in `scripts/build_exam_data.py` (`417` total items), updated `tests/test_build_exam_data.py`, and rebuilt `docs/` web data.

## 2026-12-23 — Full Study Wiki & Interactive Browser Exam Simulator
- Expanded `Agent-Patterns/README.md` with per-pattern walkthroughs (all 10 patterns), comparison matrix, 50/50 exam tie-breakers, and corrected `unittest` command.
- Added viewable and Pyodide-runnable `.py` source pages (`workflow_patterns.py`, `autonomous_and_guarded_agents.py`, `cert_diagnostics.py`, `Capstone/assistant.py`) to `scripts/build_wiki_data.py` and `docs/`.
- Added `scripts/build_wiki_data.py` to bundle all 46 repository Markdown guides, scenarios, deep dives, cheat sheets, refreshers, Jupyter notebooks (`D1`–`D8`), and Python lab modules into `docs/wiki-data.js`.
- Added `scripts/build_exam_data.py` to parse all 9 Markdown exam/question files (`382` items) into `docs/exams-data.js` and `docs/exams-data.json`.
- Built static Study Wiki + Exam Simulator SPA in `docs/` (`index.html`, `styles.css`, `app.js`, `README.md`) with full-text search, Table of Contents, notebook cell rendering, Mermaid support, internal `.md` link routing, Timed Exam Mode, Study/Practice Mode, Custom Domain Drills (`D1`–`D8`), `100–1,000` scaled scoring (`720` pass threshold), and `localStorage` persistence.
- Added `.github/workflows/pages.yml` for automatic GitHub Pages builds and `tests/test_build_exam_data.py` + `tests/test_build_wiki_data.py` (`unittest`).

## 2026-12-20 — Agentic Development Setup
- Added shared operating contract (`AGENTS.md`), platform entry points (`GEMINI.md`, `CLAUDE.md`), and handoff/log files (`SESSION-HANDOFF.md`, `WORKLOG.md`).
- Added reusable authoring templates under `TEMPLATES/` (question, scenario, study guide, mock exam).
- Added dual-platform skill `ccdvf-authoring` in both `.agents/skills/` and `.claude/skills/`.
- Added Claude Code subagents in `.claude/agents/` (`exam-content-author`, `technical-reviewer`, `pedagogy-reviewer`, `blueprint-auditor`).
- Added stdlib validation script `scripts/validate_repo.py`.

## 2026-12-20 — Initial Standalone Extraction (`7292f41`)
- Extracted full `CCDV-F` suite (65 files) into standalone repo with archived `v1.0` & `v1.1` PDFs under `official-guides/`.
- Updated `README.md` with Quick Start, `Mock-Exam-8-Full-Length-Hard.md`, layout tree, and standalone relative links.
- Verified `tests/` (29/29) and `Capstone/` (7/7) unit tests passing.
