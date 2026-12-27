# 🎓 Claude Certified Developer – Foundations (`CCDV-F`) Exam Prep

**Active Blueprint:** `v1.1` (Effective Dec 7, 2026) · **Practice Bank:** **`627` items** · **Official Guides:** [v1.1 PDF](./official-guides/Claude_Certified_Developer_-_Foundations_Exam_Guide_Updated_Dec_7.pdf) · [v1.0 PDF](./official-guides/Claude_Certified_Developer-Foundations_Exam_Guide_v1_0.pdf) · [v1.0 → v1.1 Delta](./V1.0-to-V1.1-Delta.md)

A standalone, Python 3.12+ preparation suite for **`CCDV-F`**. Every guide, diagnostic, scenario, and mock exam targets the **December 2026 scenario-based, prose-heavy format** (`70` items in `120` minutes).

---

## 🧭 Start Here: Pick Your Track

| Your Goal | Start Here | Next Step |
|---|---|---|
| **⚡ Exam-Week Refresh** *(1–2 hours)* | [One-Doc Master Notes](./Refreshers/CCDV-F-One-Doc-Master-Notes.md) | [Comparison-Matrices.md](./Cheat-Sheets/Comparison-Matrices.md) → [Pre-Exam-Refresher.md](./Refreshers/Pre-Exam-Refresher.md) ([Printable PDF](./Refreshers/CCDV-F-Pre-Exam-Refresher-Printable.pdf)) |
| **🎯 Timed Practice** *(Reading stamina & hard traps)* | [Mock-Exam-14 (Verbose Traps, 35Q)](./Mock-Exams/Mock-Exam-14-Verbose-Reading-Pressure-Hard.md) | [Mock-Exam-12 (Full 70Q Split-Pane)](./Mock-Exams/Mock-Exam-12-Full-Length-Split-Pane-Sim.md) → [Diagnostics `AD01`–`AD25`](./Artifact-Diagnostics/Diagnostics.md) |
| **📚 Full Guided Study** *(New to Claude API / SDK)* | [LEARNING-ACTION-PLAN.md](./LEARNING-ACTION-PLAN.md) | Study top 4 domains first (`64%` of score): [D2 (20%)](./Domain-Study-Guides/D2-Applications-and-Integration.md) → [D1 (17%)](./Domain-Study-Guides/D1-Agents-and-Workflows.md) → [D6 (15%)](./Domain-Study-Guides/D6-Prompt-and-Context-Engineering.md) → [D5 (12%)](./Domain-Study-Guides/D5-Model-Selection-and-Optimization.md) |

> **⏱️ Candidate Reality Check (`70` Items / `120` Min):** Real exam candidates report **~1m40s per question** with half-page scenarios and 10–15 line options. Practice reading constraints **first** using the [6-Step Question Analysis Framework](./Scenario-Bank/Question-Analysis-Framework.md) and the **5-Step Trace Reading Order** in [Scenarios.md](./Scenario-Bank/Scenarios.md), and run timed drills in the [Browser Exam Simulator](./docs/README.md) (`python -m http.server 8000 --directory docs`).

---

## 📋 Exam at a Glance (`v1.1`)

| Attribute | Detail |
|---|---|
| **Items & Time** | **70 items** (`60` scored, `10` unscored pretest) in **120 minutes** (~1.7 min/item) |
| **Format** | Scenario-based single-select (`A`–`D`) and `Select TWO` (`A`–`E`) in Pearson VUE split-pane UI |
| **Passing Score** | **720** scaled (`100`–`1,000` scale) · Fee **`$125 USD`** · Valid **12 months** |
| **Retakes** | **14 / 30 / 90 days** after 1st / 2nd / 3rd failed attempt (max 4 in 12 months) |
| **Reschedule / Cancel** | Up to **1 hour** before OnVUE online; **48 hours** before test center |
| **Top 4 Domains (`64%`)** | `D2` Apps & Integration (`20%`) · `D1` Agents & Workflows (`17%`) · `D6` Prompt & Context (`15%`) · `D5` Model Selection (`12%`) |
| **Remaining (`36%`)** | `D4` Eval & Debugging (`10%`) · `D8` Tools & MCP (`10%`) · `D3` Claude Code (`8%`) · `D7` Security & Safety (`8%`) |

Full objective breakdown: [Exam-Blueprint.md](./Exam-Blueprint.md) · Skill-by-skill map: [Coverage-Matrix.md](./Coverage-Matrix.md).

---

## 🧠 5 Builder Rules & 8 Memory Lines

**5 Core Engineering Rules** *(when two options look right, pick the one that satisfies these)*:
1. **Deterministic over discretionary:** If something must *always* happen (or *never* happen), enforce it in a hook, deny rule, or tool handler—never just a prompt.
2. **Diagnose the layer:** Inspect traces (`stop_reason`, `usage`, context, tool args) before touching the prompt.
3. **Measure before optimizing:** Find the dominant cost/failure driver in data first—never guess.
4. **Untrusted by default:** Treat web pages, retrieved docs, and tool outputs as data, never instructions.
5. **Simplest mechanism that fits:** Prefer the cheapest tier and simplest pattern that passes every binding constraint.

| Domain | One-Line Memory Cue |
|---|---|
| **D1 Agents (`17%`)** | Workflow if the path is known; agent if it depends on what it finds; hook what must always happen. |
| **D2 Apps (`20%`)** | Read `stop_reason`; retry only transient errors (`429`/`5xx`, not `400`/`404`/spend cap); pin what must not change. |
| **D3 Claude Code (`8%`)** | Know where rules live: `CLAUDE.md` (guidance), `settings.json` (override, `deny` wins), Hook (guarantee), Skill (procedure), Plugin (distribution). |
| **D4 Evals (`10%`)** | Measure with a held-out golden set and per-slice checks; trust an LLM judge only after calibration (`κ >= 0.70`). |
| **D5 Cost (`12%`)** | Cheapest tier that passes the eval; fix the dominant cost driver (caching prefix, `effort`, batching). |
| **D6 Context (`15%`)** | Fresh/pruned context beats bloated context; ground in documents and allow `"not found"` / `null`. |
| **D7 Security (`8%`)** | Untrusted input, deterministic guards, least privilege, API keys server-side only. |
| **D8 Tools & MCP (`10%`)** | The description is the interface; return minimal shaped results; pick built-in, custom, Skill, or MCP by where it lives. |

---

## 🗂️ Directory & Navigation Guide

| Folder / Area | What It Contains | Best Starting File |
|---|---|---|
| **[Domain-Study-Guides/](./Domain-Study-Guides/D2-Applications-and-Integration.md)** | `8` deep-dive guides (`D1`–`D8`, 100% weight) with diagrams, Python 3.12+ examples, and split-pane bug-hunt drills (`§8.3`). | [D2](./Domain-Study-Guides/D2-Applications-and-Integration.md) · [D1](./Domain-Study-Guides/D1-Agents-and-Workflows.md) · [D6](./Domain-Study-Guides/D6-Prompt-and-Context-Engineering.md) · [D5](./Domain-Study-Guides/D5-Model-Selection-and-Optimization.md) · [D4](./Domain-Study-Guides/D4-Eval-Testing-and-Debugging.md) · [D8](./Domain-Study-Guides/D8-Tools-and-MCP.md) · [D3](./Domain-Study-Guides/D3-Claude-Code.md) · [D7](./Domain-Study-Guides/D7-Security-and-Safety.md) |
| **[Mock-Exams/](./Mock-Exams/Mock-Exam-14-Verbose-Reading-Pressure-Hard.md)** | **`595` mock items:** **`Mock-11`–`14`** (`175` items, Dec 2026 exhibit-heavy parity) + `Mock-1`–`10` (earlier warmups). | [Mock-14 (Verbose Traps)](./Mock-Exams/Mock-Exam-14-Verbose-Reading-Pressure-Hard.md) · [Mock-13 (Dec 2026)](./Mock-Exams/Mock-Exam-13-Dec-2026-Deep-Scenarios-Hard.md) · [Mock-12 (70Q Split-Pane)](./Mock-Exams/Mock-Exam-12-Full-Length-Split-Pane-Sim.md) |
| **[Question-Bank/](./Question-Bank/Questions.md)** | `32` weighted standalone items (`Q01`–`Q32`) with full per-letter rationales. | [Questions.md](./Question-Bank/Questions.md) |
| **[Scenario-Bank/](./Scenario-Bank/Scenarios.md)** | `25` realistic case studies (`S01`–`S25`) with code/config artifacts, `11` cross-domain deep dives, 6-step framework, and `Level 1`–`3` exercises. | [Scenarios.md](./Scenario-Bank/Scenarios.md) · [Question-Analysis-Framework.md](./Scenario-Bank/Question-Analysis-Framework.md) · [Progressive-Exercises.md](./Scenario-Bank/Progressive-Exercises.md) |
| **[Artifact-Diagnostics/](./Artifact-Diagnostics/Diagnostics.md)** | `25` broken log, trace, config, and Python-code debugging cases (`AD01`–`AD25`). | [Diagnostics.md](./Artifact-Diagnostics/Diagnostics.md) |
| **[Cheat-Sheets/](./Cheat-Sheets/Quick-Reference.md)** | 1-page syntax reference, `9` trade-off comparison matrices, and look-alike distractor eliminator. | [Quick-Reference.md](./Cheat-Sheets/Quick-Reference.md) · [Comparison-Matrices.md](./Cheat-Sheets/Comparison-Matrices.md) · [Exam-Distractors-and-Lookalikes.md](./Cheat-Sheets/Exam-Distractors-and-Lookalikes.md) |
| **[Refreshers/](./Refreshers/CCDV-F-One-Doc-Master-Notes.md)** | Single-document master notes, 15-min exam-day drill, A–Z glossary, checklists, top 12 mistakes, and printable HTML/PDF. | [One-Doc Master Notes](./Refreshers/CCDV-F-One-Doc-Master-Notes.md) · [Pre-Exam-Refresher.md](./Refreshers/Pre-Exam-Refresher.md) · [Technical-Glossary-and-Checklists.md](./Refreshers/Technical-Glossary-and-Checklists.md) |
| **Mistake Log** | Unified pre-populated exam traps + engineering post-mortem journal. | [Error-Notebook.md](./Error-Notebook.md) |
| **[Agent-Patterns/](./Agent-Patterns/README.md) · [Capstone/](./Capstone/README.md) · [Notebooks/](./Notebooks/README.md)** | `10` runnable agent/safety patterns, integrated 8-domain assistant, `cert_diagnostics.py`, and `8` offline/live Jupyter notebooks (`D1`–`D8`). | [Agent-Patterns/README.md](./Agent-Patterns/README.md) · [Notebooks/README.md](./Notebooks/README.md) · [Capstone/README.md](./Capstone/README.md) |
| **[docs/](./docs/README.md)** | Interactive browser Study Wiki (`50` pages + per-page notes) & Simplified Exam Simulator (`627` items). | [docs/README.md](./docs/README.md) |

---

## 🚀 Quick Start (Local Labs & Tests)

```powershell
# 1. Run diagnostics & agent-pattern unit tests (Python 3.12+, stdlib unittest)
python -m unittest discover -s tests -t . -v

# 2. Run integrated 8-domain Capstone tests
python -m unittest discover -s Capstone -t Capstone -v

# 3. Validate links & required files
python scripts/validate_repo.py

# 4. Launch the interactive Study Wiki & Exam Simulator locally
python -m http.server 8000 --directory docs
```

---

## 📝 Notes & Maintenance
- **Agentic setup:** Shared rules in [AGENTS.md](./AGENTS.md), [GEMINI.md](./GEMINI.md), [CLAUDE.md](./CLAUDE.md), [SESSION-HANDOFF.md](./SESSION-HANDOFF.md), and [WORKLOG.md](./WORKLOG.md); templates in [TEMPLATES/](./TEMPLATES/); validation in `scripts/validate_repo.py`.
- **Attribution & currency:** Official exam content, weights, and policies belong to Anthropic. Always verify post-December 2026 updates in Anthropic Partner Academy before booking.
