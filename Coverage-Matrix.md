# 📊 `CCDV-F` Coverage Matrix (`v1.1`)

Maps all **24 named skills** across Domains 1–8 of `CCDV-F` (`v1.1`, Effective December 7, 2026) directly to their exact section anchor inside `Domain-Study-Guides/`, scenarios (`S01`–`S25`), diagnostics (`AD01`–`AD25`), `cert_diagnostics.py` utilities, question bank, and mock exams (`Mock-Exam-1`–`14`).

**Status Key:** ✅ `Covered`

---

| Domain & Skill (`v1.1`) | Skill Guide Section | Status | Scenarios (`Scenarios.md`) | Diagnostics (`Diagnostics.md`) | `cert_diagnostics.py` Function(s) | Questions (`Questions.md`) | Mock Exams (`1`–`14`) |
|---|---|---|---|---|---|---|---|
| 🤖 **D1.1** Architecture and Runtime Selection | [D1 §4.1](./Domain-Study-Guides/D1-Agents-and-Workflows.md#41-architecture-and-runtime-selection) | ✅ `Covered` | `S01`, `S02` | `AD01` | — | `Q01`, `Q02` | `1`–`14` (`17%` weight) |
| 🤖 **D1.2** Agent SDK Construction and Hooks | [D1 §4.2](./Domain-Study-Guides/D1-Agents-and-Workflows.md#42-agent-sdk-construction-and-hooks) | ✅ `Covered` | `S03`, `S25` | `AD01`, `AD13`, `AD20` | — | `Q03`, `Q04` | `1`–`14` |
| 🤖 **D1.3** Agent Pattern Diagnosis | [D1 §4.3](./Domain-Study-Guides/D1-Agents-and-Workflows.md#43-agent-pattern-diagnosis-isolating-loop-context-and-tooling-defects) | ✅ `Covered` | `S04` | `AD02` | — | `Q05` | `1`–`14` |
| 🌐 **D2.1** Messages API Mechanics | [D2 §4.1](./Domain-Study-Guides/D2-Applications-and-Integration.md#41-messages-api-mechanics) | ✅ `Covered` | `S05`, `S06` | `AD03`, `AD11`, `AD21` | `parse_sse_stream()` | `Q06`, `Q07` | `1`–`14` (`20%` weight) |
| 🌐 **D2.2** Application Boundary and Surface Behavior | [D2 §4.2](./Domain-Study-Guides/D2-Applications-and-Integration.md#42-application-boundary-and-surface-behavior-first-party-api-vs-managed-surfaces) | ✅ `Covered` | `S07` | `AD04`, `AD22` | — | `Q08`, `Q09` | `1`–`14` |
| 🌐 **D2.3** Configuration and SDLC Integration | [D2 §4.3](./Domain-Study-Guides/D2-Applications-and-Integration.md#43-configuration-and-sdlc-integration-versioning-prompts-schemas-and-model-pins) | ✅ `Covered` | `S08`, `S25` | `AD04`, `AD14` | — | `Q10` | `1`–`14` |
| 🌐 **D2.4** Integration Resilience | [D2 §4.4](./Domain-Study-Guides/D2-Applications-and-Integration.md#44-integration-resilience-files-api--cloud-parity) | ✅ `Covered` | `S09`, `S23` | `AD03`, `AD05`, `AD16`, `AD19`, `AD21` | `parse_sse_stream()` | `Q11` | `1`–`14` |
| 💻 **D3.1** Claude Code Operation | [D3 §4.1](./Domain-Study-Guides/D3-Claude-Code.md#41-claude-code-operation-memory-hygiene-plan-mode-and-permission-modes) | ✅ `Covered` | `S10`, `S24`, `S25` | `AD06`, `AD14`, `AD23` | — | `Q12`, `Q13` | `1`–`14` (`8%` weight) |
| 💻 **D3.2** Claude Code Customization and Extension | [D3 §4.2](./Domain-Study-Guides/D3-Claude-Code.md#42-claude-code-customization-and-extension-hooks-rules-skills-subagents-and-plugins) | ✅ `Covered` | `S11` | `AD06`, `AD23` | `select_capability_mechanism()` | `Q14` | `1`–`14` |
| 🧪 **D4.1** Evaluation Design | [D4 §4.1](./Domain-Study-Guides/D4-Eval-Testing-and-Debugging.md#41-evaluation-design-tiered-checks-passk-vs-passk-and-judge-calibration) | ✅ `Covered` | `S12` | `AD07`, `AD24`, `AD25` | `score_mock_exam()` | `Q15`, `Q16` | `1`–`14` (`10%` weight) |
| 🧪 **D4.2** Failure-Mode Diagnosis | [D4 §4.2](./Domain-Study-Guides/D4-Eval-Testing-and-Debugging.md#42-failure-mode-diagnosis-isolating-integration-defects-from-model-errors) | ✅ `Covered` | `S13` | `AD07`, `AD15`, `AD16`, `AD24`, `AD25` | — | `Q17` | `1`–`14` |
| 💰 **D5.1** Generation Mechanics and Model Options | [D5 §4.1](./Domain-Study-Guides/D5-Model-Selection-and-Optimization.md#41-generation-mechanics-and-model-options) | ✅ `Covered` | `S14` | `AD08`, `AD15` | `validate_thinking_config()` | `Q18`, `Q19` | `1`–`14` (`12%` weight) |
| 💰 **D5.2** Model Tier Selection and Release Planning | [D5 §4.2](./Domain-Study-Guides/D5-Model-Selection-and-Optimization.md#42-model-tier-selection-and-release-planning) | ✅ `Covered` | `S15` | `AD08`, `AD25` | `validate_thinking_config()` | `Q20` | `1`–`14` |
| 💰 **D5.3** Cost Diagnosis and Optimization | [D5 §4.3](./Domain-Study-Guides/D5-Model-Selection-and-Optimization.md#43-cost-diagnosis-and-layered-prompt-caching) | ✅ `Covered` | `S16` | `AD05`, `AD15`, `AD17`, `AD18` | `validate_cache_breakpoints()` | `Q21` | `1`–`14` |
| ✍️ **D6.1** Context Management for Long-Running Sessions | [D6 §4.1](./Domain-Study-Guides/D6-Prompt-and-Context-Engineering.md#41-context-management-for-long-running-sessions) | ✅ `Covered` | `S17` | `AD02`, `AD12`, `AD17` | `validate_cache_breakpoints()` | `Q22`, `Q23` | `1`–`14` (`15%` weight) |
| ✍️ **D6.2** Prompt Revision | [D6 §4.2](./Domain-Study-Guides/D6-Prompt-and-Context-Engineering.md#42-prompt-revision-evidence-driven-iteration-and-instruction-hierarchy) | ✅ `Covered` | `S18` | `AD09` | — | `Q24` | `1`–`14` |
| ✍️ **D6.3** Structured Output and Defensive Parsing | [D6 §4.3](./Domain-Study-Guides/D6-Prompt-and-Context-Engineering.md#43-structured-output-and-defensive-parsing) | ✅ `Covered` | `S18` | `AD09`, `AD19` | `validate_thinking_config()` | `Q25` | `1`–`14` |
| ✍️ **D6.4** Grounding and Source Citation | [D6 §4.4](./Domain-Study-Guides/D6-Prompt-and-Context-Engineering.md#44-grounding-and-source-citation) | ✅ `Covered` | `S19` | `AD09`, `AD24` | — | `Q26` | `1`–`14` |
| 🔒 **D7.1** Prompt Injection and Jailbreak Defense | [D7 §4.1](./Domain-Study-Guides/D7-Security-and-Safety.md#41-prompt-injection-and-jailbreak-defense) | ✅ `Covered` | `S20` | `AD10`, `AD22` | — | `Q27` | `1`–`14` (`8%` weight) |
| 🔒 **D7.2** Deterministic Guardrails and Least Privilege | [D7 §4.2](./Domain-Study-Guides/D7-Security-and-Safety.md#42-deterministic-guardrails-and-least-privilege) | ✅ `Covered` | `S20` | `AD10`, `AD13`, `AD14`, `AD20`, `AD22` | — | `Q28` | `1`–`14` |
| 🔒 **D7.3** API Key and Credential Handling | [D7 §4.3](./Domain-Study-Guides/D7-Security-and-Safety.md#43-api-key-and-credential-handling) | ✅ `Covered` | `S21` | `AD10` | — | `Q29` | `1`–`14` |
| 🛠️ **D8.1** Tool Design and Response Shaping | [D8 §4.1](./Domain-Study-Guides/D8-Tools-and-MCP.md#41-tool-design-and-response-shaping) | ✅ `Covered` | `S22` | `AD01` | — | `Q30` | `1`–`14` (`10%` weight) |
| 🛠️ **D8.2** MCP Server Development and Integration | [D8 §4.2](./Domain-Study-Guides/D8-Tools-and-MCP.md#42-mcp-server-development-and-integration-mcp230) | ✅ `Covered` | `S22`, `S25` | `AD04` | `select_capability_mechanism()` | `Q31` | `1`–`14` |
| 🛠️ **D8.3** Capability Mechanism Selection | [D8 §4.3](./Domain-Study-Guides/D8-Tools-and-MCP.md#43-capability-mechanism-selection-choosing-between-tools-mcp-skills-hooks-and-subagents) | ✅ `Covered` | `S11`, `S22` | `AD06` | `select_capability_mechanism()` | `Q32` | `1`–`14` |

---

## Coverage Summary

- ✅ **Covered:** `24 / 24` skills (`100%`) mapped across `Domain-Study-Guides/D1`–`D8`, `25` scenarios (`S01`–`S25`), `25` diagnostic artifacts (`AD01`–`AD25`), **10 runnable agent architectures & patterns** in [Agent-Patterns/](Agent-Patterns/README.md), 5 [cert_diagnostics.py](./cert_diagnostics.py) utilities, `47` question-bank items (`Q01`–`Q47`), and `595` mock-exam items (`642` total) across [Mock-Exam-1](./Mock-Exams/Mock-Exam-1.md)–[Mock-Exam-14](./Mock-Exams/Mock-Exam-14-Verbose-Reading-Pressure-Hard.md).
- 🎯 **Recommended Exam-Parity Practice Focus:** Prioritize **`Mock-Exam-11`–`14`** (`175` items with `100%` code/log/usage exhibits and `105+` option words matching Dec 2026 live pacing); treat `Mock-Exam-1`–`10` and `Questions.md` as optional foundational warmups.
