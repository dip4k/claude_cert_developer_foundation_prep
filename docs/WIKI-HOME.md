# 🎓 Claude Certified Developer – Foundations (`CCDV-F`)

Welcome to the interactive **Study Wiki & Exam Simulator** for **`CCDV-F` (Blueprint `v1.1`, Effective Dec 7, 2026)**. Everything you need is organized here in plain English—no setup required.

> **🚀 Fastest Start:** Open [**📘 One-Doc Master Notes**](./Refreshers/CCDV-F-One-Doc-Master-Notes.md) for the complete `8`-domain summary, or jump straight into [**📝 Exam Simulator (`627` items)**](#simulator).

---

## 🧭 Choose Your Path

| If you have... | Start Here | Next Step |
|---|---|---|
| **⚡ 1–2 Hours** *(Exam-week refresh)* | [**One-Doc Master Notes**](./Refreshers/CCDV-F-One-Doc-Master-Notes.md) | [Comparison Matrices](./Cheat-Sheets/Comparison-Matrices.md) → [Pre-Exam Refresher](./Refreshers/Pre-Exam-Refresher.md) |
| **🎯 A Few Days** *(Timed exam stamina)* | [**Exam Simulator (`627` items)**](#simulator) | Sit `Mock-Exam-14` (`35Q`) & `Mock-Exam-12` (`70Q / 120m`) → [Diagnostics (`AD01`–`AD25`)](./Artifact-Diagnostics/Diagnostics.md) |
| **📚 1–2 Weeks** *(Full guided study)* | [**Learning Action Plan**](./LEARNING-ACTION-PLAN.md) | Top `4` domains (`64%` of score): [D2 (20%)](./Domain-Study-Guides/D2-Applications-and-Integration.md) → [D1 (17%)](./Domain-Study-Guides/D1-Agents-and-Workflows.md) → [D6 (15%)](./Domain-Study-Guides/D6-Prompt-and-Context-Engineering.md) → [D5 (12%)](./Domain-Study-Guides/D5-Model-Selection-and-Optimization.md) |

---

## 📋 Exam at a Glance (`v1.1`)

| Detail | Specification |
|---|---|
| **Questions & Time** | **70 items** (`60` scored, `10` unscored pretest) in **120 minutes** (~1m40s per item) |
| **Format** | Scenario-based single-select (`A`–`D`) and `Select TWO` (`A`–`E`) in split-pane view |
| **Passing Score & Fee** | **720** scaled (`100`–`1,000`) · **`$125 USD`** · Valid **12 months** |
| **Retakes & Reschedule** | **14 / 30 / 90 days** after fails (max 4/year) · **1h** OnVUE / **48h** test center |
| **Domain Weights** | `D2` (`20%`) · `D1` (`17%`) · `D6` (`15%`) · `D5` (`12%`) · `D4` (`10%`) · `D8` (`10%`) · `D3` (`8%`) · `D7` (`8%`) |

---

## 🧠 5 Engineering Rules & 8 Memory Cues

1. **Deterministic over discretionary:** Enforce must-always / must-never rules in hooks, `deny` rules, schemas, or tool handlers—never prompts alone.
2. **Diagnose the layer first:** Inspect `stop_reason`, `usage`, retrieved context, and tool arguments before editing prompts.
3. **Measure before optimizing:** Identify the dominant cost or failure driver in data before changing models or caching.
4. **Treat external data as untrusted:** Treat web pages, retrieved documents, and tool outputs as data, never instructions.
5. **Simplest mechanism that fits:** Pick the lowest-cost tier and simplest pattern that satisfies every binding constraint.

| Domain | Weight | One-Line Memory Cue |
|---|---:|---|
| [**D1 Agents & Workflows**](./Domain-Study-Guides/D1-Agents-and-Workflows.md) | `17%` | Workflow when the path is known; bounded agent when steps depend on findings; hook what must always happen. |
| [**D2 Apps & Integration**](./Domain-Study-Guides/D2-Applications-and-Integration.md) | `20%` | Read `stop_reason`; retry only transient errors (`429`/`5xx`, never `400`/`404`/spend caps); pin production models. |
| [**D3 Claude Code**](./Domain-Study-Guides/D3-Claude-Code.md) | `8%` | `CLAUDE.md` (guidance), `settings.json` (`deny` wins), Hook (guarantee), Skill (procedure), Plugin (bundle). |
| [**D4 Eval & Debugging**](./Domain-Study-Guides/D4-Eval-Testing-and-Debugging.md) | `10%` | Gate with held-out golden sets and slice checks; trust an LLM judge only after calibration (`κ >= 0.70`). |
| [**D5 Model Selection & Cost**](./Domain-Study-Guides/D5-Model-Selection-and-Optimization.md) | `12%` | Cheapest tier that passes the eval; fix the dominant driver (cache prefix, `effort`, or batching). |
| [**D6 Prompt & Context**](./Domain-Study-Guides/D6-Prompt-and-Context-Engineering.md) | `15%` | Fresh or pruned context beats bloated threads; ground in documents and allow `"not found"` / `null`. |
| [**D7 Security & Safety**](./Domain-Study-Guides/D7-Security-and-Safety.md) | `8%` | Isolate untrusted content, enforce least privilege deterministically, and keep API keys server-side. |
| [**D8 Tools & MCP**](./Domain-Study-Guides/D8-Tools-and-MCP.md) | `10%` | The description is the interface; return minimal shaped results; pick built-in, custom, Skill, or MCP by ownership. |

---

## 🗂️ Quick Wiki Navigation

- **Guides & Blueprint:** [Exam Blueprint](./Exam-Blueprint.md) · [v1.0 → v1.1 Delta](./V1.0-to-V1.1-Delta.md) · [Coverage Matrix](./Coverage-Matrix.md)
- **Scenarios & Debugging:** [25 Engineering Scenarios](./Scenario-Bank/Scenarios.md) · [6-Step Question Framework](./Scenario-Bank/Question-Analysis-Framework.md) · [Progressive Exercises](./Scenario-Bank/Progressive-Exercises.md) · [25 Artifact Diagnostics (`AD01`–`AD25`)](./Artifact-Diagnostics/Diagnostics.md)
- **Cheat Sheets & Review:** [One-Doc Master Notes](./Refreshers/CCDV-F-One-Doc-Master-Notes.md) · [Comparison Matrices](./Cheat-Sheets/Comparison-Matrices.md) · [Quick Reference](./Cheat-Sheets/Quick-Reference.md) · [Exam Distractors](./Cheat-Sheets/Exam-Distractors-and-Lookalikes.md) · [Glossary & Checklists](./Refreshers/Technical-Glossary-and-Checklists.md) · [Error Notebook](./Error-Notebook.md)
- **Interactive Practice:** [Practice Notebooks (`D1`–`D8` in Browser)](./Notebooks/README.md) · [Exam Simulator (`627` Items)](#simulator)

---

## 🎓 Other Claude Certification Prep Suites

| Track | Focus | Open Wiki & Simulator |
|---|---|---|
| **Claude Certified Architect – Foundations (`CCAR-F`)** | Systems architecture, 5 domains, 6 production scenarios (`400` items) | [Open `CCAR-F`](https://dip4k.github.io/claude_cert_architect_foundation_prep/) |
| **Claude Certified Developer – Professional (`CCDV-P`)** | Production integration, `OTel`, `ZDR`, guardrails, fleet ops (`312` items) | [Open `CCDV-P`](https://dip4k.github.io/claude_cert_developer_professional_prep/) |
| **Claude Certified Architect – Professional (`CCAR-P`)** | Enterprise design, cloud residency, governance, `ADR`s (`310` items) | [Open `CCAR-P`](https://dip4k.github.io/claude_cert_architect_professional_prep/) |
