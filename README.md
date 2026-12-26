# 🎓 Claude Certified Developer – Foundations (`CCDV-F`) Exam Prep

**Active Blueprint:** `Version 1.1` (Effective December 7, 2026) · **Exam Code:** `CCDV-F` · **Official Guides:** [v1.1 PDF (Dec 7, 2026)](./official-guides/Claude_Certified_Developer_-_Foundations_Exam_Guide_Updated_Dec_7.pdf) · [v1.0 PDF](./official-guides/Claude_Certified_Developer-Foundations_Exam_Guide_v1_0.pdf) · [v1.0 → v1.1 Delta](./V1.0-to-V1.1-Delta.md)

This standalone repository is a complete, Python-first preparation suite for the **Claude Certified Developer – Foundations (`CCDV-F`)** certification (**`592` total practice items** across 8 domain guides, 16 trace diagnostics, 4 refreshers/cheat sheets, 32 question-bank items, 10x 35-item sprints, and 3x 70-item full-length simulations).

- **Interactive Practice:** [Start Exam Simulator →](#simulator) to drill all `592` items timed or by domain (or run `python -m http.server 8000 --directory docs` locally; see [docs/README.md](./docs/README.md)).

---

## 🧭 Start Here: Choose Your Focus

| Goal | Best Starting Point | What You Get |
|---|---|---|
| **⚡ Quick Refresher** *(Short on time / exam week)* | [Quick-Reference.md](./Cheat-Sheets/Quick-Reference.md) → [Pre-Exam-Refresher.md](./Refreshers/Pre-Exam-Refresher.md) | 1-page `v1.1` rules, `CLAUDE.md` vs. `settings.json` & 6 permission modes, 10-second rules, and [Exam-Distractors-and-Lookalikes.md](./Cheat-Sheets/Exam-Distractors-and-Lookalikes.md) ([Complete Refresher](./Refreshers/CCDV-F-Complete-Exam-Refresher.md) · [Printable PDF](./Refreshers/CCDV-F-Pre-Exam-Refresher-Printable.pdf)). |
| **🎯 Exam Practice & Split-Pane Drills** *(Dec 2026 `v1.1` focus)* | [Mock-Exam-13-Dec-2026-Deep-Scenarios-Hard.md](./Mock-Exams/Mock-Exam-13-Dec-2026-Deep-Scenarios-Hard.md) → [Mock-Exam-12-Full-Length-Split-Pane-Sim.md](./Mock-Exams/Mock-Exam-12-Full-Length-Split-Pane-Sim.md) | Split-pane case studies with longer code artifacts (`70`-item / `120`-min full mirror `Mock-Exam-12`, `35`-item deep scenarios `Mock-Exam-13` & `Mock-Exam-11`, `Mock-Exam-10` shared clusters, `Mock-Exam-9` troubleshooting, `Mock-Exam-7` & `8` full simulations), [Artifact-Diagnostics/Diagnostics.md](./Artifact-Diagnostics/Diagnostics.md) (`16` broken trace/config cases), and [Question-Bank/Questions.md](./Question-Bank/Questions.md) (`32` items). |
| **📚 Full Guided Study** *(New to Claude API / SDK)* | [LEARNING-ACTION-PLAN.md](./LEARNING-ACTION-PLAN.md) → [Domain Study Guides](./Domain-Study-Guides/D2-Applications-and-Integration.md) | **14-Day** or **4-Day** track starting with the top 4 domains (`64%` of score: `D2 20%`, `D1 17%`, `D6 15%`, `D5 12%`), paired with [Scenarios.md](./Scenario-Bank/Scenarios.md), [Notebooks/](./Notebooks/README.md), and [Capstone/](./Capstone/README.md). |

---

## 🚀 Quick Start (Local Labs & Tests)

1. **Follow a study track:** Open [LEARNING-ACTION-PLAN.md](./LEARNING-ACTION-PLAN.md) (14-Day Standard or 4-Day Sprint).
2. **Run the verification suites (Python 3.12+, stdlib `unittest`):**
   ```powershell
   # Diagnostics + Agent Patterns tests
   python -m unittest discover -s tests -t . -v

   # Integrated 8-domain Capstone tests
   python -m unittest discover -s Capstone -t Capstone -v
   ```
3. **Practice hands-on in Jupyter:** See [Notebooks/README.md](./Notebooks/README.md) for the 8 domain-aligned notebooks (`D1`–`D8`), supporting **Offline Simulation Mode** (no API key) and **Live API Mode** (via `.env`).

---

## 1. Exam Logistics at a Glance

| Attribute | Verified Detail (`v1.1`, Effective Dec 7, 2026) |
|---|---|
| **Credential & Code** | Claude Certified Developer – Foundations (`CCDV-F`) |
| **Total Items** | **70 items** (60 scored, 10 unscored pretest items mixed invisibly) |
| **Item Format** | Scenario-based multiple-choice and multiple-response items (each states how many options to select) |
| **Time Limit** | **120 minutes** (~1.7 minutes per item) |
| **Passing Standard** | Scaled score of **720** on a **100–1,000** scale (criterion-referenced) |
| **Fee & Delivery** | **`$125 USD`**; proctored via Pearson VUE (OnVUE online or test center), registered through Anthropic Partner Academy |
| **Validity & Renewal** | **12 months**; free non-proctored on-time renewal assessment on Partner Academy |
| **Retake Policy** | Waiting periods of **14 / 30 / 90 days** after 1st / 2nd / 3rd failed attempt (max 4 attempts in 12 months) |
| **Cancel / Reschedule** | Up to **1 hour** before OnVUE online appointments; up to **48 hours** before test center appointments |
| **Code Profile** | Repository examples use **Python 3.12+** (`anthropic>=2.14.0`, `claude-agent-sdk`, `mcp>=2.3.0`, stdlib `unittest`) |

---

## 2. Recommended Study Path

Work through the highest-weight domains first (`Domain 2: 20%`, `Domain 1: 17%`, `Domain 6: 15%`, `Domain 5: 12%`—together **64%** of the scored exam), then complete the remaining four domains (`4`, `8`, `3`, `7`), practice diagnostics, and sit the timed mock exams.

```mermaid
---
config:
  fontFamily: "Arial, sans-serif"
  flowchart:
    padding: 16
---
flowchart TD
    BP["1. Exam-Blueprint.md &\nCoverage-Matrix.md"] --> HIGH["2. High-Weight Guides\n(D2 20%, D1 17%,\nD6 15%, D5 12%)"]
    HIGH --> CORE["3. Remaining Guides\n(D4 10%, D8 10%,\nD3 8%, D7 8%)"]
    CORE --> LABS["4. Scenarios.md, Labs &\ncert_diagnostics.py"]
    LABS --> QB["5. Questions.md (32)\n+ Error-Notebook.md"]
    QB --> MOCK["6. Mock-Exam-1..8.md\n+ Pre-Exam-Refresher.md"]
```

---

## 3. Complete Suite Navigation

### Blueprint, Mapping & Tracking
- 🧭 [LEARNING-ACTION-PLAN.md](./LEARNING-ACTION-PLAN.md) — Course content review + exact file-by-file 14-day and 4-day study sequences.
- 🗺️ [Exam-Blueprint.md](./Exam-Blueprint.md) — All 8 domains, exact weights, and all 24 named skills from the `v1.1` official guide.
- 🔁 [V1.0-to-V1.1-Delta.md](./V1.0-to-V1.1-Delta.md) — Exact changes between the `v1.0` and `v1.1` (Dec 7, 2026) exam blueprints.
- 📊 [Coverage-Matrix.md](./Coverage-Matrix.md) — Skill-by-skill mapping to domain guides, scenarios, diagnostics, questions, and mock exams.
- 📓 [Error-Notebook.md](./Error-Notebook.md) — Mistake-tracking template plus 8 pre-populated high-yield `CCDV-F` traps.

### Domain Study Guides (`100%` Blueprint Coverage)
1. 🤖 [D1: Agents and Workflows (17%)](./Domain-Study-Guides/D1-Agents-and-Workflows.md)
2. 🌐 [D2: Applications and Integration (20%)](./Domain-Study-Guides/D2-Applications-and-Integration.md)
3. 💻 [D3: Claude Code (8%)](./Domain-Study-Guides/D3-Claude-Code.md)
4. 🧪 [D4: Eval, Testing, and Debugging (10%)](./Domain-Study-Guides/D4-Eval-Testing-and-Debugging.md)
5. 💰 [D5: Model Selection and Optimization (12%)](./Domain-Study-Guides/D5-Model-Selection-and-Optimization.md)
6. ✍️ [D6: Prompt and Context Engineering (15%)](./Domain-Study-Guides/D6-Prompt-and-Context-Engineering.md)
7. 🔒 [D7: Security and Safety (8%)](./Domain-Study-Guides/D7-Security-and-Safety.md)
8. 🛠️ [D8: Tools and MCP (10%)](./Domain-Study-Guides/D8-Tools-and-MCP.md)

### Scenarios & Deep-Dive Guides
- 🎬 [Scenario-Bank/Scenarios.md](./Scenario-Bank/Scenarios.md) — 24 realistic Foundations engineering scenarios (`S01`–`S24`) with constraints, trade-offs, and model solutions, plus **11 cross-domain Deep-Dive Learning Guides** covering all 8 domains and 24 named skills (`D1.1`–`D8.3`):
  1. [Agent Runtime, Cloud Parity & Subagent Isolation](./Scenario-Bank/Agent-Runtime-Isolation-Deep-Dive.md) (`D1.1`–`D1.3`)
  2. [Structured Data Extraction](./Scenario-Bank/Structured-Extraction-Deep-Dive.md) (`D1.1`, `D2.1`, `D4.2`, `D5.1`, `D6.3`)
  3. [SSE Streaming, Error Semantics & Context Compaction](./Scenario-Bank/Streaming-Resilience-Context-Deep-Dive.md) (`D2.1`, `D2.4`, `D6.1`)
  4. [Surface Boundaries, Cloud Parity & Model Lifecycle](./Scenario-Bank/Surface-Parity-Model-Lifecycle-Deep-Dive.md) (`D2.2`, `D2.3`, `D2.4`, `D5.2`)
  5. [Multi-Turn Tool Loops, `stop_reason` & Escalation Handoffs](./Scenario-Bank/Multi-Turn-Tool-Loop-Escalation-Deep-Dive.md) (`D1.1`, `D1.3`, `D2.1`, `D8.1`)
  6. [Claude Code, SDLC Config & Team Extensions](./Scenario-Bank/Claude-Code-SDLC-Deep-Dive.md) (`D2.3`, `D3.1`, `D3.2`)
  7. [Evaluation, LLM-as-Judge & Failure Diagnosis](./Scenario-Bank/Eval-Judge-Diagnosis-Deep-Dive.md) (`D4.1`, `D4.2`, `D5.2`)
  8. [Prompt Caching, Model Tiers & Cost Cliffs](./Scenario-Bank/Prompt-Caching-Cost-Deep-Dive.md) (`D2.1`, `D5.2`, `D5.3`)
  9. [Prompt Revision, Grounding & Full-Context vs. RAG](./Scenario-Bank/Prompt-Grounding-RAG-Deep-Dive.md) (`D2.2`, `D6.2`, `D6.4`)
  10. [Indirect Prompt Injection, Hooks & Credential Security](./Scenario-Bank/Security-Hooks-Isolation-Deep-Dive.md) (`D1.2`, `D7.1`–`D7.3`, `D8.1`)
  11. [Tools, MCP Servers & Capability Selection](./Scenario-Bank/Tools-MCP-Capability-Deep-Dive.md) (`D8.1`–`D8.3`)

### Diagnostics, Cheat Sheets, Refreshers & Practice Exams
- 🔬 [Artifact-Diagnostics/Diagnostics.md](./Artifact-Diagnostics/Diagnostics.md) — 25 log, trace, config, and Python-code debugging cases (`AD01`–`AD25`) with root causes and rejected alternatives.
- ⚡ [Cheat-Sheets/Quick-Reference.md](./Cheat-Sheets/Quick-Reference.md) — 1-page API, CLI, caching-floor, and schema syntax reference.
- 🎯 [Cheat-Sheets/Exam-Distractors-and-Lookalikes.md](./Cheat-Sheets/Exam-Distractors-and-Lookalikes.md) — Canonical look-alike pairs, incompatible-parameter / HTTP error matrix, and red-flag distractor elimination.
- 📖 [Refreshers/CCDV-F-Complete-Exam-Refresher.md](./Refreshers/CCDV-F-Complete-Exam-Refresher.md) — Complete study refresher with code/schema patterns, pacing, and 50/50 tie-breakers ([Printable HTML](./Refreshers/CCDV-F-Pre-Exam-Refresher-Printable.html) · [Printable PDF](./Refreshers/CCDV-F-Pre-Exam-Refresher-Printable.pdf)).
- 🚀 [Refreshers/Pre-Exam-Refresher.md](./Refreshers/Pre-Exam-Refresher.md) — 15-minute exam-day rapid drill (10-second rules, flashcards, pacing cues, and teach-back prompts).
- ❓ [Question-Bank/Questions.md](./Question-Bank/Questions.md) — 32 weighted, scenario-driven items with full A/B/C/D rationales.
- **Mock Exams (`10` 35-Item Timed Sprints + `3` Full-Length 70-Item Simulations):**
  - [Mock Exam 1](./Mock-Exams/Mock-Exam-1.md) · [Mock Exam 2](./Mock-Exams/Mock-Exam-2.md) · [Mock Exam 3](./Mock-Exams/Mock-Exam-3.md) · [Mock Exam 4](./Mock-Exams/Mock-Exam-4.md) · [Mock Exam 5](./Mock-Exams/Mock-Exam-5.md) · [Mock Exam 6](./Mock-Exams/Mock-Exam-6.md)
  - [Mock Exam 7 — Full-Length (70 Items / 120 Min)](./Mock-Exams/Mock-Exam-7-Full-Length.md)
  - [Mock Exam 8 — Full-Length Hard Mode (70 Items / 120 Min)](./Mock-Exams/Mock-Exam-8-Full-Length-Hard.md)
  - [Mock Exam 9 — Dec 2026 Lengthy Troubleshooting Sprint (35 Items / 60 Min)](./Mock-Exams/Mock-Exam-9-Troubleshooting-Hard.md)
  - [Mock Exam 10 — Shared-Scenario Clusters (35 Items / 60 Min)](./Mock-Exams/Mock-Exam-10-Shared-Scenarios-Hard.md)
  - [Mock Exam 11 — Split-Pane Code & Prose Intensive (35 Items / 60 Min)](./Mock-Exams/Mock-Exam-11-Split-Pane-Code-Prose-Hard.md)
  - [Mock Exam 12 — Full-Length Split-Pane Live Exam Mirror (70 Items / 120 Min)](./Mock-Exams/Mock-Exam-12-Full-Length-Split-Pane-Sim.md)
  - [Mock Exam 13 — Dec 2026 Post-Update Deep Scenarios (35 Items / 60 Min)](./Mock-Exams/Mock-Exam-13-Dec-2026-Deep-Scenarios-Hard.md)
- 🌐 **Interactive Browser Simulator:** [docs/README.md](./docs/README.md) — Split-pane timed exam & study-mode UI for all `592` items (runs locally or via GitHub Pages; rebuilt from `.md` via `python scripts/build_exam_data.py`).

### Runnable Python 3.12+ Diagnostics, Agent Patterns & Practice Notebooks
- 🤖 [Agent-Patterns/README.md](./Agent-Patterns/README.md) — Runnable Python 3.12+ implementations of all **10 exam-tested agent types, workflow patterns, and safety architectures** ([`workflow_patterns.py`](./Agent-Patterns/workflow_patterns.py), [`autonomous_and_guarded_agents.py`](./Agent-Patterns/autonomous_and_guarded_agents.py), and 10 `unittest` cases in [`tests/test_agent_patterns.py`](./tests/test_agent_patterns.py)).
- 📓 [Notebooks/README.md](./Notebooks/README.md) — 8 domain-aligned Jupyter practice notebooks (`D1`–`D8`) with GitHub rendering, exam-term highlights, Offline Simulation Mode, and reloadable `.env` Live API Mode.
- 🏗️ [Capstone/README.md](./Capstone/README.md) — Integrated 8-domain **Enterprise AI Document and Workflow Assistant** (`assistant.py`, `mcp_docs_server.py`, and 7 `unittest` verification cases in `test_capstone.py`).
- 🧩 [cert_diagnostics.py](./cert_diagnostics.py) — Stdlib diagnostic tools for SSE stream parsing, layered cache-breakpoint validation, capability mechanism selection, adaptive thinking/prefill guards, and mock exam scoring.
- 🧪 [tests/test_cert_diagnostics.py](./tests/test_cert_diagnostics.py) — 23 `unittest` cases across `test_cert_diagnostics.py` (13) and `test_agent_patterns.py` (10).

---

## 4. Repository Layout

```text
claude_cert_developer_foundation_prep/
├── README.md
├── LEARNING-ACTION-PLAN.md
├── Exam-Blueprint.md
├── V1.0-to-V1.1-Delta.md
├── Coverage-Matrix.md
├── Error-Notebook.md
├── cert_diagnostics.py
├── official-guides/          # Archived CCDV-F v1.0 & v1.1 PDF exam guides
├── TEMPLATES/                # Authoring formats (question, scenario, guide, mock)
├── docs/                     # Interactive browser exam simulator (GitHub Pages)
├── scripts/                  # Repo validator & exam data builder
├── .agents/skills/           # Antigravity / Gemini skills
├── .claude/                  # Claude Code skills & specialized subagents
├── AGENTS.md / GEMINI.md / CLAUDE.md
├── SESSION-HANDOFF.md / WORKLOG.md
├── Domain-Study-Guides/      # D1–D8 study guides (100% blueprint weight)
├── Scenario-Bank/            # 24 scenarios + 11 cross-domain deep dives
├── Artifact-Diagnostics/     # 25 log, trace, config & code debugging cases (AD01–AD25)
├── Cheat-Sheets/             # Quick reference + distractors & look-alikes
├── Refreshers/               # Complete refresher + printable HTML/PDF + 15-min drill
├── Question-Bank/            # 32 weighted items with full A/B/C/D rationales
├── Mock-Exams/               # 10x 35-item sprints + 3x 70-item full-length sims
├── Agent-Patterns/           # 10 runnable agent/workflow/safety patterns
├── Notebooks/                # D1–D8 Jupyter practice notebooks
├── Capstone/                 # Integrated 8-domain assistant + tests
└── tests/                    # unittest suite for diagnostics & agent patterns
```

---

## 5. Agentic Development Setup

This repository is pre-configured for **Antigravity (Gemini)** and **Claude Code**:
- **Shared rules & context:** [AGENTS.md](./AGENTS.md), [GEMINI.md](./GEMINI.md), [CLAUDE.md](./CLAUDE.md), [SESSION-HANDOFF.md](./SESSION-HANDOFF.md), and [WORKLOG.md](./WORKLOG.md)
- **Format templates:** [TEMPLATES/](./TEMPLATES/) (question, scenario, study guide, mock exam)
- **Authoring skill:** [.agents/skills/ccdvf-authoring/SKILL.md](./.agents/skills/ccdvf-authoring/SKILL.md) and [.claude/skills/ccdvf-authoring/SKILL.md](./.claude/skills/ccdvf-authoring/SKILL.md)
- **Claude Code subagents:** `.claude/agents/` (`exam-content-author`, `technical-reviewer`, `pedagogy-reviewer`, `blueprint-auditor`)
- **Validation script:** `python scripts/validate_repo.py`

## 6. Notes
- This prep hub is extracted from the [AI Engineer Unified Master Roadmap V2](https://github.com/dip4k/AI-Engineer-Unified-Master-Roadmap-V2) repository so you can clone, study, and track progress for `CCDV-F` independently. Some domain guide headers and `Coverage-Matrix.md` still mention core module IDs (`M00`–`M14`) as optional background study references from that roadmap.
- Official exam content, weights, and policies belong to Anthropic; verify any post-December 2026 updates in Anthropic Partner Academy before booking your exam.
