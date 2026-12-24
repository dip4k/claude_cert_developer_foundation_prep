# WORKLOG.md — Progress & Change Log

Record meaningful content updates, blueprint revisions, review findings, and verification results here (newest first).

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
