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

> **⏱️ Candidate Reality Check (`70` Items / `120` Min):** Real exam candidates report **~1m40s per question** with half-page scenarios and 10–15 line options. Practice reading constraints **first** using the [6-Step Question Analysis Framework](./Scenario-Bank/Question-Analysis-Framework.md) and the **5-Step Trace Reading Order** in [Scenarios.md](./Scenario-Bank/Scenarios.md), and run timed drills directly in the **Exam Simulator** tab (`627` items).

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

## 🗂️ Study Wiki & Exam Guide Map

| Resource Area | What You Learn | Start Here |
|---|---|---|
| **Domain Study Guides (`D1`–`D8`)** | Full coverage of all `8` domains and `24` blueprint skills (`100%` weight), diagrams, Python patterns, and diagnostics. | [D2](./Domain-Study-Guides/D2-Applications-and-Integration.md) · [D1](./Domain-Study-Guides/D1-Agents-and-Workflows.md) · [D6](./Domain-Study-Guides/D6-Prompt-and-Context-Engineering.md) · [D5](./Domain-Study-Guides/D5-Model-Selection-and-Optimization.md) · [D4](./Domain-Study-Guides/D4-Eval-Testing-and-Debugging.md) · [D8](./Domain-Study-Guides/D8-Tools-and-MCP.md) · [D3](./Domain-Study-Guides/D3-Claude-Code.md) · [D7](./Domain-Study-Guides/D7-Security-and-Safety.md) |
| **Timed Mock Exams (`595` Items)** | `Mock-11`–`14` (`175` items, Dec 2026 exhibit-heavy parity) + `Mock-1`–`10` warmups, all playable in the **Exam Simulator**. | [Mock-14 (Verbose Traps)](./Mock-Exams/Mock-Exam-14-Verbose-Reading-Pressure-Hard.md) · [Mock-13 (Dec 2026)](./Mock-Exams/Mock-Exam-13-Dec-2026-Deep-Scenarios-Hard.md) · [Mock-12 (70Q Full-Length)](./Mock-Exams/Mock-Exam-12-Full-Length-Split-Pane-Sim.md) |
| **Question Bank (`32` Items)** | Standalone weighted drills (`Q01`–`Q32`) with full per-letter rationales and exam hints. | [Questions.md](./Question-Bank/Questions.md) |
| **Scenarios & Deep Dives** | `25` engineering case studies (`S01`–`S25`), `11` cross-domain deep dives, 6-step framework, and `Level 1`–`3` exercises. | [Scenarios.md](./Scenario-Bank/Scenarios.md) · [Question-Analysis-Framework.md](./Scenario-Bank/Question-Analysis-Framework.md) · [Progressive-Exercises.md](./Scenario-Bank/Progressive-Exercises.md) |
| **Artifact Diagnostics (`25` Cases)** | Broken logs, traces, configs, and Python snippets to debug (`AD01`–`AD25`). | [Diagnostics.md](./Artifact-Diagnostics/Diagnostics.md) |
| **Cheat Sheets & Notes** | 1-page syntax reference, `9` trade-off matrices, distractor eliminator, glossary, and single-doc master notes. | [One-Doc Master Notes](./Refreshers/CCDV-F-One-Doc-Master-Notes.md) · [Comparison-Matrices.md](./Cheat-Sheets/Comparison-Matrices.md) · [Quick-Reference.md](./Cheat-Sheets/Quick-Reference.md) · [Exam-Distractors-and-Lookalikes.md](./Cheat-Sheets/Exam-Distractors-and-Lookalikes.md) |
| **Mistake Log & Checklists** | Unified exam traps + engineering post-mortem log, A–Z glossary, and exam-day checklists. | [Error-Notebook.md](./Error-Notebook.md) · [Technical-Glossary-and-Checklists.md](./Refreshers/Technical-Glossary-and-Checklists.md) · [Pre-Exam-Refresher.md](./Refreshers/Pre-Exam-Refresher.md) |
| **Interactive Code Labs & Simulator** | Browser-runnable Python notebooks (`D1`–`D8`), architecture patterns, Capstone reference engine, and the `627`-item Exam Simulator. | [Notebooks Overview](./Notebooks/README.md) · [Agent Patterns](./Agent-Patterns/README.md) · [Capstone Architecture](./Capstone/README.md) · [Simulator Guide](./docs/README.md) |

---

## 🌐 Official Anthropic Resources & Source Repository

- **Official Documentation, Courses & Training Portals:**
  - [Claude Platform Documentation](https://platform.claude.com/docs/en/home) — Messages API, Streaming, Prompt Caching, Structured Outputs, Citations, and Context Editing.
  - [Claude Code Documentation](https://code.claude.com/docs/en/) — `CLAUDE.md` memory hierarchy, `settings.json` precedence, Hooks, Skills, Subagents, and MCP config.
  - **Anthropic Academy & Skilljar Courses (By Domain):**
    - *D1/D2/D4/D5/D6/D7:* **Building with the Claude API** ([Claude Academy](https://academy.claude.com/courses/building-with-the-claude-api) · [Skilljar](https://anthropic.skilljar.com/claude-with-the-anthropic-api))
    - *D3/D5/D7:* **Claude Code in Action** ([Claude Academy](https://academy.claude.com/courses/claude-code-in-action) · [Skilljar](https://anthropic.skilljar.com/claude-code-in-action))
    - *D1/D3/D8:* **Introduction to Agent Skills** ([Claude Academy](https://academy.claude.com/courses/introduction-to-agent-skills) · [Skilljar](https://anthropic.skilljar.com/introduction-to-agent-skills))
    - *D8 (Tools & MCP):* **Introduction to Model Context Protocol** ([Claude Academy](https://academy.claude.com/courses/introduction-to-model-context-protocol) · [Skilljar](https://anthropic.skilljar.com/introduction-to-model-context-protocol)) & **Model Context Protocol: Advanced Topics** ([Claude Academy](https://academy.claude.com/courses/model-context-protocol-advanced-topics) · [Skilljar](https://anthropic.skilljar.com/model-context-protocol-advanced-topics))
    - *D1/D2/D4/D5 Cloud Parity:* **Claude with Amazon Bedrock** ([Claude Academy](https://academy.claude.com/courses/claude-with-amazon-bedrock) · [Skilljar](https://anthropic.skilljar.com/claude-with-amazon-bedrock)) · **Claude with Google Cloud's Vertex AI** ([Claude Academy](https://academy.claude.com/courses/claude-with-google-clouds-vertex-ai) · [Skilljar](https://anthropic.skilljar.com/claude-with-google-clouds-vertex-ai))
    - *Certification Track (Partner Network):* [Anthropic Partner Academy (`anthropic-partners.skilljar.com`)](https://anthropic-partners.skilljar.com) (partner-gated `CCDV-F` tracks and Pearson VUE exam scheduling).
  - [Anthropic Engineering: Building Effective Agents](https://www.anthropic.com/engineering/building-effective-agents) & [Demystifying Evals for AI Agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents).
  - [Model Context Protocol (`MCP`) Specification](https://modelcontextprotocol.io/specification/2026-07-28) & [Anthropic Data Retention / Privacy Controls](https://privacy.anthropic.com/en/articles/10023548-how-long-do-you-store-personal-data).
- **Source Code & Offline Labs:** Browse the full source code, notebooks, and local runner instructions on [GitHub (`dip4k/claude_cert_developer_foundation_prep`)](https://github.com/dip4k/claude_cert_developer_foundation_prep).
- **Attribution & Currency:** Official exam objectives, weights, and policies belong to Anthropic. Always verify post-December 2026 updates in Anthropic Partner Academy before booking.
