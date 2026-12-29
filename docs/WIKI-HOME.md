# 🎓 Claude Certified Developer – Foundations (`CCDV-F`)

Welcome to the interactive **Study Wiki & Exam Simulator** for **`CCDV-F` (Blueprint `v1.1`, Effective Dec 7, 2026)**. Everything you need is organized here in plain English—no setup required.

> **🚀 Fastest Start:** Open [**📘 One-Doc Master Notes**](./Refreshers/CCDV-F-One-Doc-Master-Notes.md) for the complete `8`-domain summary, or jump straight into [**📝 Exam Simulator (`642` items)**](#simulator).

---

## 🧭 Choose Your Path

| If you have... | Start Here | Next Step |
|---|---|---|
| **⚡ 1–2 Hours** *(Exam-week refresh)* | [**One-Doc Master Notes**](./Refreshers/CCDV-F-One-Doc-Master-Notes.md) | [Comparison Matrices](./Cheat-Sheets/Comparison-Matrices.md) → [Pre-Exam Refresher](./Refreshers/Pre-Exam-Refresher.md) |
| **🎯 A Few Days** *(Timed exam stamina)* | [**Exam Simulator (`642` items)**](#simulator) | Sit `Mock-Exam-14` (`35Q`) & `Mock-Exam-12` (`70Q / 120m`) → [Diagnostics (`AD01`–`AD25`)](./Artifact-Diagnostics/Diagnostics.md) |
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

| Domain | Weight | 🧠 Domain Memory Anchor |
|---|---:|---|
| [**D1 Agents & Workflows**](./Domain-Study-Guides/D1-Agents-and-Workflows.md) | `17%` | Start by asking whether the steps are known in advance. Keep fixed sequences in application code, use a bounded agent only when the next step depends on what Claude discovers, and enforce must-never-fail rules in a deterministic hook rather than a prompt warning. |
| [**D2 Apps & Integration**](./Domain-Study-Guides/D2-Applications-and-Integration.md) | `20%` | Treat every API call as a stateless contract driven by structured fields like `stop_reason` rather than generated prose. Retry only temporary rate-limit or server failures—never invalid requests or spend caps—and pin dated model snapshots so production behavior stays stable. |
| [**D3 Claude Code**](./Domain-Study-Guides/D3-Claude-Code.md) | `8%` | Separate advisory guidance from enforced policy and pick the narrowest scope that fits. Put conventions in `CLAUDE.md`, repeatable procedures in Skills, and hard rules in `deny` settings or exit-code-`2` hooks—bundling them as a Plugin when shared across repos. |
| [**D4 Eval & Debugging**](./Domain-Study-Guides/D4-Eval-Testing-and-Debugging.md) | `10%` | Inspect traces before rewriting prompts, because prompt edits cannot fix broken retrieval or missing tool outputs. Gate changes with a held-out golden set using `pass^k` for reliability, and trust an LLM judge only after verifying it matches human reviewers. |
| [**D5 Model Selection & Cost**](./Domain-Study-Guides/D5-Model-Selection-and-Optimization.md) | `12%` | Measure the actual workload before upgrading models or rewriting prompts. Choose the smallest model tier that reliably passes your evaluation, then fix the single dominant cost driver—broken cache ordering, excess effort, or synchronous work that can be batched. |
| [**D6 Prompt & Context**](./Domain-Study-Guides/D6-Prompt-and-Context-Engineering.md) | `15%` | Treat the context window as limited working memory where irrelevant history weakens reasoning. Prune stale tool outputs and clear history on task switches instead of stuffing prompts, enforce output schemas, and explicitly allow `"not found"` or `null` to prevent guessing. |
| [**D7 Security & Safety**](./Domain-Study-Guides/D7-Security-and-Safety.md) | `8%` | Assume external inputs can be misleading and prompt instructions can bend under pressure. Move hard boundaries outside the model using tool-less quarantine subagents, deterministic path and URL checks, least-privilege permissions, and server-side API keys. |
| [**D8 Tools & MCP**](./Domain-Study-Guides/D8-Tools-and-MCP.md) | `10%` | Claude sees a tool through its name, schema, and description—not its backend code—so clarify formats and return compact fields with `isError: false` on valid empty searches. Share backend logic freely, but pick each tool, Skill, or `MCPServer` by ownership and permissions. |

---

## 🗂️ Quick Wiki Navigation

- **Guides & Blueprint:** [Exam Blueprint](./Exam-Blueprint.md) · [v1.0 → v1.1 Delta](./V1.0-to-V1.1-Delta.md) · [Coverage Matrix](./Coverage-Matrix.md)
- **Scenarios & Debugging:** [25 Engineering Scenarios](./Scenario-Bank/Scenarios.md) · [6-Step Question Framework](./Scenario-Bank/Question-Analysis-Framework.md) · [Progressive Exercises](./Scenario-Bank/Progressive-Exercises.md) · [25 Artifact Diagnostics (`AD01`–`AD25`)](./Artifact-Diagnostics/Diagnostics.md)
- **Cheat Sheets & Review:** [One-Doc Master Notes](./Refreshers/CCDV-F-One-Doc-Master-Notes.md) · [Comparison Matrices](./Cheat-Sheets/Comparison-Matrices.md) · [Quick Reference](./Cheat-Sheets/Quick-Reference.md) · [Exam Distractors](./Cheat-Sheets/Exam-Distractors-and-Lookalikes.md) · [Glossary & Checklists](./Refreshers/Technical-Glossary-and-Checklists.md) · [Error Notebook](./Error-Notebook.md)
- **Interactive Practice:** [Practice Notebooks (`D1`–`D8` in Browser)](./Notebooks/README.md) · [Exam Simulator (`642` Items)](#simulator)

---

## 🎓 Other Claude Certification Prep Suites

| Track | Focus | Open Wiki & Simulator |
|---|---|---|
| **Claude Certified Architect – Foundations (`CCAR-F`)** | Systems architecture, 5 domains, 6 production scenarios (`400` items) | [Open `CCAR-F`](https://dip4k.github.io/claude_cert_architect_foundation_prep/) |
| **Claude Certified Developer – Professional (`CCDV-P`)** | Production integration, `OTel`, `ZDR`, guardrails, fleet ops (`312` items) | [Open `CCDV-P`](https://dip4k.github.io/claude_cert_developer_professional_prep/) |
| **Claude Certified Architect – Professional (`CCAR-P`)** | Enterprise design, cloud residency, governance, `ADR`s (`310` items) | [Open `CCAR-P`](https://dip4k.github.io/claude_cert_architect_professional_prep/) |
