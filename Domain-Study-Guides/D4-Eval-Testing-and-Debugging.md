# 🧪 Domain 4: Eval, Testing, and Debugging (`10%`)

🎯 **Blueprint Target:** ~6 of 60 scored items · 🔑 **Named Skills (`v1.1`):** `Evaluation Design`, `Failure-Mode Diagnosis` · 🗺️ [Coverage Matrix](../Coverage-Matrix.md)

---

## 1. Exam Scope & Objective Coverage Map

Domain 4 accounts for **10% of scored items** (~6 of 60 scored questions on `CCDV-F v1.1`). It tests whether you can build layered evaluation harnesses with deterministic Python checks, calibrated Large Language Model (`LLM`) judges, and `pass@k` or `pass^k` reliability metrics. You must also isolate whether a trace failure starts in your **integration layer** or the **model's output** before rewriting prompts.

| `v1.1` Named Skill | Study Guide Section | Scenario Bank (`Scenarios.md`) | Artifact Diagnostics (`Diagnostics.md`) | Question Bank (`Questions.md`) |
|---|---|---|---|---|
| **1. Evaluation Design** | [Section 3](#3-core-mental-model-three-tier-eval-funnel--layer-isolation), [Section 4.1](#41-evaluation-design-tiered-checks-passk-vs-passk-and-judge-calibration), [Section 5](#5-progressive-worked-examples-python-312), [Section 6](#6-decision-frameworks--constraint-flip-scenarios) | [`S12`](../Scenario-Bank/Scenarios.md#s12--uncalibrated-llm-as-judge--passk-vs-passk-d41), [Deep Dive](../Scenario-Bank/Eval-Judge-Diagnosis-Deep-Dive.md) | [`AD07`](../Artifact-Diagnostics/Diagnostics.md#ad07--ci-eval-gate-passes-broken-citations-d41-d42), [`AD24`](../Artifact-Diagnostics/Diagnostics.md#ad24--comma-unsafe-float-parser-184050-to-10-zero-cited_text-billing-confusion--tuning-set-judge-leak-d41-d42-d64), [`AD25`](../Artifact-Diagnostics/Diagnostics.md#ad25--blind-modelparameter-upgrade-regression--retired-model-http-404-cutover-d41-d42-d52) | [`Q15`](../Question-Bank/Questions.md#domain-4-eval-testing-and-debugging-q15q17), [`Q16`](../Question-Bank/Questions.md#domain-4-eval-testing-and-debugging-q15q17) |
| **2. Failure-Mode Diagnosis** | [Section 4.2](#42-failure-mode-diagnosis-isolating-integration-defects-from-model-errors), [Section 7](#7-failure-modes--troubleshooting) | [`S13`](../Scenario-Bank/Scenarios.md#s13--isolating-integration-vs-model-failure-d42-failure-mode-diagnosis), [Deep Dive](../Scenario-Bank/Eval-Judge-Diagnosis-Deep-Dive.md) | [`AD07`](../Artifact-Diagnostics/Diagnostics.md#ad07--ci-eval-gate-passes-broken-citations-d41-d42), [`AD15`](../Artifact-Diagnostics/Diagnostics.md#ad15--empty-thinking-blocks--high-output-bill--max_tokens-truncation-d42-d51-d53), [`AD16`](../Artifact-Diagnostics/Diagnostics.md#ad16--streamed-input_json_delta-partial-parse--csv-in-document-block-d24-d42), [`AD24`](../Artifact-Diagnostics/Diagnostics.md#ad24--comma-unsafe-float-parser-184050-to-10-zero-cited_text-billing-confusion--tuning-set-judge-leak-d41-d42-d64), [`AD25`](../Artifact-Diagnostics/Diagnostics.md#ad25--blind-modelparameter-upgrade-regression--retired-model-http-404-cutover-d41-d42-d52) | [`Q17`](../Question-Bank/Questions.md#domain-4-eval-testing-and-debugging-q15q17) |

With the exam blueprint mapped out, let us check the foundational skills you need—and where developer knowledge diverges from architecture—before diving into the evaluation pipeline.

---

## 2. Prerequisites & Exam Focus

Before studying Domain 4, make sure you are comfortable with Python `unittest`, JSON assertions, basic probability (`p^k` and `1 - (1 - p)^k`), and reading logged API traces (`retrieved_chunks`, `tool_use` and `tool_result` blocks, and `stop_reason`). These fundamentals matter because you will use probability to choose between reliability metrics and inspect raw traces to separate infrastructure bugs from prompt issues. On `CCDV-F`, this domain tests **hands-on eval engineering**: calibrating LLM judges with **Cohen's kappa (`κ >= 0.70`)**, mitigating position, verbosity, self-preference, and drift biases, distinguishing `pass@k` from `pass^k`, tracking `Precision`, `Recall`, and `F1`, and isolating **integration-layer defects** before rewriting prompts.

---

## 3. Core Mental Model: Three-Tier Eval Funnel & Layer Isolation

Shipping a Claude application without systematic evaluations means guessing whether a prompt edit, tool-schema tweak, or model snapshot upgrade broke production. An effective Quality Assurance (`QA`) pipeline is a **three-tier funnel** that runs from fastest and cheapest to richest, followed by a **layer-isolation step** whenever a gate fails:

```mermaid
---
config:
  fontFamily: "Arial, sans-serif"
  flowchart:
    padding: 16
---
flowchart TD
    E1["1. Tier 1 Deterministic Checks\n(Schema, Keys, Cited IDs)"] --> E2["2. Calibrated LLM Judge\n(Held-Out kappa >= 0.70)"]
    E2 --> E3{"3. Slice Gate (pass^k /\npass@k) + 5-10% Audit"}
    E3 -->|"Pass"| SHIP["Promote Release /\nMonitor Live Drift"]
    E3 -->|"Fail -> Isolate Layer First"| I1["1. Check Data / Retrieval\n(Retrieved Chunks, ACLs)"]
    I1 --> I2["2. Check Tools / SSE / stop_reason\n(Revise Prompt Last)"]
```

> **📊 Watch Out — Simpson's Paradox in Release Evals:** An overall `93%` pass rate across `1,000` evals can hide a `-12%` regression inside a critical niche cohort (such as storm claims or non-English tickets). Always gate releases **per slice/segment** and pair automated scores with `5–10%` stratified human audits.

> **🏆 Two Golden Rules at the End of the Funnel**
> 1. **Verify the integration layer before rewriting prompts:** Adding `"NEVER HALLUCINATE"` to fix a broken Retrieval-Augmented Generation (`RAG`) filter only masks the real bug, because prompt wording cannot supply documents that the retriever never fetched.
> 2. **Prefer structure over prompting:** For malformed parameters or format drift, tighten the tool schema or enforce structured outputs (see [Domain 2](./D2-Applications-and-Integration.md) and [Domain 6](./D6-Prompt-and-Context-Engineering.md)) instead of adding more prose instructions, because schema enforcement constrains token generation directly at decoding time.

---

## 4. Concepts & Technical Deep Dives

### 4.1 Evaluation Design: Tiered Checks, `pass@k` vs. `pass^k`, and Judge Calibration

Good evaluations start by turning vague product expectations into concrete pass/fail checks before you ever write a judge prompt. By layering fast, zero-cost code assertions ahead of calibrated semantic grading, you catch objective bugs in milliseconds and reserve model tokens for genuine quality judgments.

#### Translating Business Requirements into Measurable Quality Criteria

Every evaluation suite should map a plain-English business requirement into three concrete artifacts: **deterministic invariants**, **isolated rubric dimensions**, and a **target release gate**. For example, take the business goal *"Our support refund assistant must resolve eligible requests accurately without inventing policy rules"*:

| Business Goal Component | Deterministic Invariant (Tier 1) | Rubric Dimension (Tier 3) | Target Release Gate |
|---|---|---|---|
| **Accurate refund decision** | The output must be valid JSON that includes the required `decision` and `citations` keys. | The judge scores policy accuracy by checking whether the eligibility outcome matches the policy document. | The release gate requires near `100%` accuracy on the regression slice and `pass^5 >= 95%`. |
| **No invented policy rules** | Every cited ID must be a subset of `retrieved_doc_ids`. | The judge scores claim-to-source groundedness and faithfulness against the retrieved text. | The release gate requires zero fabricated citations and high Precision on refusals. |
| **Safe policy boundary** | The system must refuse or escalate on out-of-policy canary inputs. | The judge scores whether the refusal tone is safe and the explanation is complete. | The release gate requires high Recall on the adversarial and canary slice. |

#### The Three Evaluation Tiers
1. **Tier 1 — Deterministic Behavioral & Regression Checks:**
   Fast Python `unittest` assertions on JSON schema validity, required tool-call arguments, citation IDs matching retrieved chunks, and expected refusals on canary inputs. Always run Tier 1 *before* paying for an LLM judge—if the JSON is malformed or a citation ID is fabricated, fail immediately in milliseconds.
   - **Citation-ID validity vs. claim-to-source groundedness:** A Tier 1 check verifies **citation-ID validity** (`cited_ids <= retrieved_doc_ids`), which catches invented document IDs at zero cost. However, a `RAG` answer can still cite a *real* document ID while making an unsupported or contradicted claim. Catching that requires **claim-to-source groundedness (faithfulness)**, which a Tier 3 calibrated judge grades against the actual chunk text.
2. **Tier 2 — Golden Sets (Regression vs. Capability Evals):**
   - **Start & composition:** Start early with **20–50 cases from real failures** (scrubbing Personally Identifiable Information (`PII`) first), include balanced **"must trigger" vs. "must NOT trigger"** lookalikes alongside edge cases, version the golden set like code, and **never copy golden cases into the prompt** as few-shot examples.
   - **Regression evals & promotion:** Regression evals test curated production edge cases that the system *already* handles reliably. Set explicit per-metric/per-slice floors (**zero failures allowed on critical behavior** vs. a small stated margin on softer judge metrics), and **promote capability cases into the regression suite** once they pass reliably.
   - **Capability evals:** Capability evals test harder stretch tasks where current pass rates are lower (for example, `60%–80%`), allowing you to measure headroom when testing a new prompt strategy or model upgrade. Never lower your regression gate to accommodate capability stretch tasks.
3. **Tier 3 — Calibrated LLM-as-Judge:**
   For open-ended quality (tone, completeness, groundedness), an LLM judge scores outputs against an explicit rubric (using a **different model** from the generator). **Never trust an uncalibrated judge.** Follow this calibration checklist:
   - **Check human agreement ceiling first:** Verify human-vs-human inter-rater agreement on your golden set before running an automated judge—set the judge target relative to that ceiling (if experts agree `94%`, do not expect higher from the judge), and clarify the rubric if experts disagree.
   - **Check failure catch rate, not just raw agreement:** On imbalanced sets (for example, `120` good / `30` bad), a judge passing `119/120` good and `22/30` bad scores `85%` raw agreement yet catches only **`27%` (`8/30`) of bad outputs**.
   - **Isolate dimensions:** Score groundedness separately from tone and formatting so strong prose cannot mask a factual error.
   - **Include an `"Unknown"` escape hatch:** Let the judge abstain when source context lacks enough evidence for a confident `PASS` or `FAIL`.
   - **Measure Cohen's kappa (κ) & re-calibrate on any change:** Target substantial judge-to-human agreement (typically `κ >= 0.7`–`0.8`). Unlike raw percent agreement, Cohen's κ corrects for agreements that occur purely by chance on imbalanced datasets. **Re-calibrate whenever the judge's model, prompt, or rubric changes** (or if `κ < 0.70`, tightening rubric boundaries rather than blindly switching to a larger judge model).

   Guard against four classic judge failure modes:
   - **Position bias:** A pairwise judge often prefers whichever answer appears first regardless of quality. Mitigate this by swapping the A/B presentation order across two passes and requiring agreement or averaging the scores.
   - **Verbosity bias:** An uncalibrated judge tends to reward longer answers over concise, accurate ones. Mitigate this by adding explicit conciseness criteria to the grading rubric.
   - **Self-preference bias:** A judge model often rates outputs generated by its own model family higher than competing outputs. Mitigate this by using an independent judge model or blinded scoring without model identifiers.
   - **Judge drift:** Judge scores can shift silently when a moving judge model alias updates in the background. Mitigate this by **pinning the judge model snapshot** and re-checking κ periodically against your human-labeled golden set.

#### Core Agent Evaluation Taxonomy

When evaluating multi-step agents, keep these five terms distinct so you know whether a failure happened in the model's reasoning, its tool calls, or the final environment state:

- **`Task`:** A task is a single test case with defined inputs, environment setup, and success criteria.
- **`Trial`:** A trial is one independent attempt by the agent to complete a task, and running multiple trials measures variance via `pass@k` or `pass^k`.
- **`Transcript`:** A transcript is the complete step-by-step execution trace, including prompts, model responses, `tool_use` and `tool_result` turns, and `stop_reason`.
- **`Outcome`:** An outcome is the actual final state of the environment or database after the trial finishes, independent of what the agent *claims* it did.
- **`Grader`:** A grader is a deterministic check, calibrated LLM judge, or human reviewer that scores a `Transcript` and/or `Outcome` against the task's criteria.
  - **Outcome vs. Transcript grading:** Grade the final **`Outcome`** (database, file, or environment state) whenever multiple valid tool-call paths can solve the task, because asserting an exact `Transcript` sequence penalizes valid alternative paths. Reserve **`Transcript`** grading for mandatory ordering or compliance invariants (such as verifying customer identity before issuing a refund).

For the full taxonomy and grading patterns, see [Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents).

#### High-Yield `v1.1` Exam Eval Rules (What Gets Tested Most)
- **Calibrate judges on a held-out set:** Never grant gating authority based on agreement against the tuning examples (`57 / 60 = 95%`); measure Cohen's `κ` on a fresh **held-out** human-labeled set first.
- **Report per-class / per-slice metrics on imbalanced sets:** Never ship on an aggregate accuracy score (`96%`) when a rare high-cost class (such as `2%` fraud) has poor recall—use deterministic exact-match per class with a minimum recall gate.
- **Assert properties across trials, not exact strings:** Generation is sampled (and `temperature=0` neither guarantees full determinism on `4.5`/`4.6` models nor is accepted on `4.7+`/`5.x` models, where `temperature` returns `HTTP 400`), so never assert character-for-character equality against one stored string; assert required properties/fields and measure pass rates across `k` trials (`pass^k` for automated pipelines, `pass@k` when humans pick the winner).
- **Lock past incidents into regression suites:** When revising a prompt, evaluate both old and new versions across multiple trials on the same golden set and add past production incidents as mandatory must-pass regression cases.

#### Consistency Metrics: `pass@k` vs. `pass^k`
Suppose a single trial succeeds with probability `p = 0.80` across `k = 5` independent runs:

| Metric | Formula | Value (`p = 0.80, k = 5`) | When to Use |
|---|---|---|---|
| **`pass@k`** | `1 - (1 - p)^k` | `1 - 0.20^5` = **`99.97%`** | Use this metric when **at least 1 of `k` attempts** must succeed, which fits offline code generation or exploration where a human or test suite picks the winning candidate. |
| **`pass^k`** | `p^k` | `0.80^5` = **`32.77%`** | Use this metric when **all `k` attempts** must succeed, which is critical for customer-facing, financial, or automated multi-turn workflows where *every* live user run must be reliable. |

Notice the dramatic gap: an `80%` per-run success rate looks great under `pass@5` (`99.97%`) but fails two-thirds of the time under `pass^5` (`32.77%`).

```python
def pass_at_k(p: float, k: int) -> float:
    """Compute pass@k: probability that at least 1 of k independent trials succeeds."""
    # Complement of all k trials failing: 1 - (1 - p)^k
    return 1.0 - (1.0 - p) ** k


def pass_pow_k(p: float, k: int) -> float:
    """Compute pass^k: probability that all k independent trials succeed."""
    # Required for automated/customer-facing workflows where every single run must pass
    return p ** k
```

#### Stratified Audits & Simpson's Paradox
Never disable human review solely because one overall accuracy average exceeds `95%`–`98%`. Under **Simpson's Paradox**, a `98%` global average can hide a `40%` failure rate on a rare cohort (such as handwritten or foreign-currency documents). Maintain a continuous **5–10% stratified audit** sampled across document types, vendors, and edge-case cohorts.

#### Core Evaluation Harness Verdict Contract
When building a fresh-instance LLM-as-judge harness, standardize the judge verdict schema and calibration threshold:

- **`verdict` (Judge):** This field records the per-dimension rubric outcome, graded separately for groundedness and tone. Accepted values are `"PASS"`, `"FAIL"`, or `"Unknown"`, where `"Unknown"` is used when source context is missing.
- **`cohens_kappa` (κ):** This metric measures chance-corrected agreement between the LLM judge and human labels as a `float` in `[-1.0, 1.0]`. Target **`κ >= 0.70`** on a held-out golden set before trusting automated judge scores.

```python
# Fresh-instance judge schema: isolate dimensions and allow "Unknown" when context is missing
judge_schema = {
    "type": "object",
    "properties": {
        "groundedness": {"type": "string", "enum": ["PASS", "FAIL", "Unknown"]},
        "tone": {"type": "string", "enum": ["PASS", "FAIL", "Unknown"]},
    },
    "required": ["groundedness", "tone"],
    "additionalProperties": False,
}
# INVALID: appending "Grade your own answer" to generator_messages triggers self-review bias.
# VALID: evaluate in a fresh messages list with a pinned judge snapshot (distinct from generator)
# and generous max_tokens so default adaptive thinking on 5.5 does not truncate the verdict.
judge_response = client.messages.create(
    model="claude-haiku-5-5",
    max_tokens=16000,
    messages=[{"role": "user", "content": f"Grade reply against policy.\n<policy>{policy_excerpt}</policy>\n<candidate>{candidate_reply}</candidate>"}],
)
production_reliability = pass_pow_k(0.80, k=5)  # 0.3277 exposes instability vs. pass@5 (0.9997)
```

Running the judge in a fresh `messages` list eliminates same-chat self-confirmation bias, and gating automated workflows on `pass^k` (`p^k`) exposes instability that `pass@k` hides. The same isolation principle applies to **fresh-instance code review**: always review generated patches in a fresh `messages` context (or an isolated subagent) rather than asking the generating session to review its own diff, which prevents same-chat confirmation bias.

#### Classification, Retrieval & Guardrail Metrics: Precision, Recall, and F1

When your Claude application performs binary or multi-class decisions—such as routing support tickets, triggering a content/policy guardrail, or filtering `RAG` chunks—raw accuracy can mislead on imbalanced datasets. Instead, track **True Positives (`TP`)** (correctly flagged positives), **False Positives (`FP`)** (benign items incorrectly flagged), and **False Negatives (`FN`)** (missed positive items) using **Precision**, **Recall**, and their harmonic mean **F1**:

- **Precision** (`TP / (TP + FP)`): Of all items the system flagged or predicted positive, how many were truly positive? Optimize Precision when **false positives are expensive** (e.g., blocking legitimate customer refunds or auto-escalating benign messages).
- **Recall** (`TP / (TP + FN)`): Of all truly positive items in the golden set, how many did the system catch? Optimize Recall when **false negatives are dangerous** (e.g., missing compliance violations, prompt-injection attempts, or critical safety triggers).
- **F1 Score** (`2 * (Precision * Recall) / (Precision + Recall)`): The F1 score balances Precision and Recall into a single number when you need to penalize extreme trade-offs between false alarms and missed detections.

#### Task-Specific Quality Metrics by Workload

Avoid forcing every workload onto a single generic score; match your primary metrics to the failure modes of the task:

| Workload | Primary Quality Metrics | Recommended Grader Tier |
|---|---|---|
| **`RAG` / Knowledge Q&A** | Track citation-ID validity, claim-to-source faithfulness or groundedness, and retrieval `Recall@k`. | Combine a Tier 1 check for citation IDs with a Tier 3 calibrated judge for faithfulness. |
| **Coding / Patch Generation** | Track unit and integration test-pass rates, using `pass@k` for human-selected patches or `pass^k` for automated runs. | Use Tier 1 execution checks such as `unittest` or a compiler. |
| **Tool-Use / Agentic Workflows** | Track tool-selection accuracy, schema and argument validity, final `Outcome` database (`DB`) or environment state, and `pass^k`. | Use Tier 1 schema assertions and `Outcome` assertions. |
| **Production Efficiency** | Track cost per successful trial (`total_tokens / successful_trials`) and 95th-percentile (`p95`) latency per successful trial. | Use deterministic telemetry and Continuous Integration (`CI`) budget gates. |

#### Offline CI Evals vs. Online/Production Evals & Test Case Coverage

A mature evaluation strategy pairs **offline CI gates** with **online production monitoring**, backed by stratified test case coverage:

| Dimension | Offline CI Evals | Online / Production Evals |
|---|---|---|
| **When it runs** | Offline evaluations run on every `PR`, prompt edit, or model snapshot bump before merge. | Online evaluations run continuously on live traffic after deployment. |
| **Data & Mechanism** | They combine a versioned golden dataset, deterministic `unittest` assertions, and a calibrated LLM judge. | They use **shadow traffic** (running a candidate prompt or model silently alongside production), **production sampling** (grading a random slice of live traces), and **drift alerts** (latency, refusal rate, and format-error spikes). |
| **Primary Goal** | The primary goal is to block regressions (`~100%` regression gate) before users see them. | The primary goal is to catch distribution shift, novel user inputs, and real-world degradation that static golden sets missed. |

To avoid blind spots, stratify your golden dataset across three **test case coverage** buckets. Always validate LLM-as-judge rubrics on a **held-out labeled set** before granting gating authority. High agreement on tuning examples (such as `57/60`) followed by `71%` on fresh production items indicates rubric overfitting:
1. **Happy path:** Happy-path cases cover core representative workflows that must pass reliably at a `~100%` regression floor so routine updates never break everyday usage.
2. **Edge cases:** Edge cases test boundary inputs such as empty strings, truncated documents, multi-turn `tool_result` chains, and ambiguous user requests that often expose brittle parsing or state handling.
3. **Adversarial & canary inputs:** Adversarial and canary inputs include prompt-injection attempts, out-of-scope policy traps, and unanswerable queries where the only valid behavior is a clean refusal or `"not found"` response.

> **📊 Reporting Rule — Slices Over Averages**
> - **Always report slice-level metrics:** A `92%` overall mean across `100` prompts can hide a `40%` failure rate on a critical `10`-item adversarial or refund-edge-case slice.
> - **Beware small sample sizes (`n = 5–10`):** At `n = 5`, one failed trial swings accuracy by **20 percentage points** (`100%` to `80%`). At `n = 10`, one failure swings it by **10 percentage points**—too noisy for release gates.

#### When to Re-Run Evals: Model Upgrades, Parameter Changes, & Model Retirements (`HTTP 404`)

Many `CCDV-F` Domain 4 questions test whether you know **what evaluation workflow to run** after changing a model snapshot, tuning a generation parameter, or handling a deprecated/retired model outage:

| Change / Trigger | Required Eval & Remediation Playbook | Common Exam Distractor (Reject) |
|---|---|---|
| **Model Upgrade** (for example, `4.5 -> 5.5`, `5.5 -> 5.6`, or tier swap `Haiku <-> Sonnet <-> Opus`) | Run the **full golden-set regression suite with per-slice breakdowns** in staging/canary before shipping. Verify structured-output adherence (`output_config.format` / `schema_enforcement_failed`), tool-trigger precision, `pass^k`, and `p95` latency/output cost against your pinned baseline. | Approving the upgrade based on overall average accuracy alone, eyeballing 5 prompts manually, or deploying `-latest` floating aliases directly to production. |
| **Parameter or Prompt Upgrade** (changing `output_config.effort`, `thinking`, `clear_thinking_20251015` `keep`, `max_tokens`, schema, or system prompt) | Change **one variable at a time**, re-run the **golden regression + deterministic `unittest` suite** across critical slices, check for `HTTP 400` incompatibilities (`budget_tokens`, `temperature`/`top_p`, prefill on `4.6+`), and inspect `cache_read_input_tokens` and `output_tokens` deltas. | Changing prompt, model, and `effort` simultaneously (impossible to isolate regressions), or checking only the examples used while tuning the change. |
| **`Deprecated` or `Retired` Model (`HTTP 404 not_found_error`)** (such as `claude-sonnet-4-5-20250929` retired `2026-11-30`) | **Never retry `404` with backoff.** Pin an active **dated replacement snapshot** (verifying `1P`, Bedrock, or Vertex schedules independently), strip removed legacy parameters (`budget_tokens` -> `thinking={"type": "adaptive"}` + `effort`, drop `temperature` and prefill), run **golden-set + slice regression evals** on staging/shadow traffic, and cut over behind a rollback-ready config. | Retrying `404` with exponential backoff, falling back blindly to an unvalidated `-latest` alias without parameter cleanup, or shipping without regression evals because it is an outage. |

---

### 4.2 Failure-Mode Diagnosis: Isolating Integration Defects from Model Errors

```mermaid
---
config:
  fontFamily: "Arial, sans-serif"
  flowchart:
    padding: 16
---
flowchart TD
    C1["1. Request\n(Tools, System, Schema)"] --> C2["2. Raw Reply\n(Check stop_reason)"]
    C2 -->|"max_tokens / Empty RAG"| INT["Fix Integration\n(Limit, ACL, is_error=true)"]
    C2 -->|"reasoning_extraction"| PRM["Fix Prompt\n(Drop Full Reasoning)"]
    C2 -->|"end_turn + Valid Data"| HND["3. Handling\n(Parser or 1 Lever)"]
```
Check the request and `stop_reason` before editing prompts so integration limits or `reasoning_extraction` refusals are fixed at the right layer.

When an evaluation fails, inspect the full request/response trace across **3 Checkpoints (1. Request → 2. Raw Reply [replay multiple times, strip to smallest failing repro] → 3. Handling)**—logging **`_request_id`**, `prompt_version`, `stop_details`, tool duration, and **Claude Agent SDK OpenTelemetry spans (beta)**—and **isolate the layer before touching the prompt**. The `CCDV-F v1.1` blueprint explicitly names and tests six failure modes (`hallucination`, `refusal`, `under_acting`, `context_loss`, `format_drift`, and `inconsistent_output`):

| Failure Mode (`v1.1`) | Integration-Layer Cause | Model-Output Cause | Root-Cause Fix (Avoid Prompt Band-Aids) |
|---|---|---|---|
| **Hallucination** (`hallucination`) | `retrieved_chunks == []` (`top_k=0`, broken Access Control List (`ACL`) filter), or a **silent tool timeout returning `"{}"` with `is_error: false`**. | Context was present, but model extrapolated past supplied facts. | Inspect tool `content` + `is_error` + `duration` together, return **`is_error: true`** with an actionable message on timeouts, and allow `"unknown"` / `"not found"`. |
| **Refusal** (`refusal`) | Untrusted input concatenated raw into `system`, or prompt asks for full step-by-step reasoning (`stop_details.category == "reasoning_extraction"` → empty content + parse error). | Overly broad negative rules in `system` caused false positives. | Isolate untrusted data in `tool_result` or Extensible Markup Language (`XML`); for **`reasoning_extraction`** (no fallback model exists), fix the prompt (remove reasoning field or ask for a 1-sentence reason); route `stop_reason == "refusal"` (`HTTP 200` + `stop_details`) cleanly. |
| **Under-Acting** (`under_acting`) | Harness omitted a tool from turn-2 `tools` (so Claude says *"Next I would..."*). | Vague tool description or model answered from parametric memory. | Send full `tools` every turn; if only some cases need a tool, state exact trigger conditions—if **every case** needs the data, **fetch it in code before the call**. |
| **Context Loss** (`context_loss`) | App truncated history prematurely, **retry logic dropped `system` or prior messages**, or compacted turn-1 rules. | Noisy unpruned tool logs drowned out early user constraints. | Re-send the stored request unchanged on retries; place standing rules in `CLAUDE.md` and `PreToolUse` hooks, and isolate bulky reads in subagents. |
| **Format Drift** (`format_drift`) | App parser broke on valid output (e.g., `"1,840.50".split(",")[0]` or parsing streamed `input_json_delta` before `content_block_stop`), or **`reasoning_extraction` refusal** left content empty. | `max_tokens` cut off JSON (`stop_reason == "max_tokens"`), or no schema was enforced. | Triage **"One parse error, three causes"**: `max_tokens` (raise limit) vs. `refusal` / `reasoning_extraction` (fix prompt) vs. `end_turn` (fix parser & enforce `output_config.format`). |
| **Inconsistent Output** (`inconsistent_output`) | Unpinned moving model alias (instead of a dated snapshot) or omitted thinking display hiding reasoning. | Label boundaries were underspecified on overlapping inputs (such as complaint versus question), or effort was uncalibrated. | Pin dated model snapshots, clarify label boundaries with few-shot rubric examples, and use `output_config.effort` with deterministic property checks. Never pass `temperature`, which returns `HTTP 400` on `4.7+` and `5.x` models (and do not majority-vote ambiguous labels). |

```python
# VALID: isolate integration-layer defects BEFORE rewriting prompts
def diagnose_trace(trace: dict) -> str:
    """Classify a failed trace as an integration-layer or model-output defect."""
    if not trace.get("retrieved_chunks"):
        return "integration_defect: empty retrieval (check timeout, ACL filter, or top_k)"
    if trace.get("missing_tools_on_followup"):
        return "integration_defect: harness dropped tools on follow-up turn"
    if trace.get("stop_reason") == "max_tokens":
        return "integration_defect: output truncated (raise max_tokens)"
    return "model_defect: inspect prompt clarity, label boundaries, or grounding rules"
```

> **Exam Perspective:** Whenever an exam trace shows `retrieved_chunks: []`, a dropped `tool_result`, or `stop_reason == "max_tokens"`, **never pick an answer that rewrites the system prompt first**—fix the integration-layer defect before evaluating model output. Once integration defects are ruled out, follow the eval-driven prompt revision workflow in [Domain 6](./D6-Prompt-and-Context-Engineering.md).

---

## 5. Progressive Worked Examples (Python 3.12+)

Now that you have seen how the three evaluation tiers fit together, let us implement Tier 1 (fast deterministic assertions) and Tier 3 (chance-corrected human calibration for an LLM judge) in Python.

### Example 1: Minimal Hello World (Tier 1 Deterministic `unittest` Gate)

Run deterministic Python checks *before* invoking an LLM judge so malformed JSON, missing keys, or fabricated citation IDs fail in milliseconds:

```python
import json
from dataclasses import dataclass


@dataclass(frozen=True)
class EvalCase:
    case_id: str
    expected_keys: tuple[str, ...]
    valid_doc_ids: frozenset[str]
    raw_output: str


def grade_deterministic(case: EvalCase) -> tuple[bool, str]:
    """Verify JSON validity, required keys, and grounded citation IDs."""
    try:
        parsed = json.loads(case.raw_output)
    except json.JSONDecodeError as exc:
        return False, f"{case.case_id}: invalid JSON ({exc})"
    missing = [k for k in case.expected_keys if k not in parsed]
    if missing:
        return False, f"{case.case_id}: missing keys {missing}"
    invented = set(parsed.get("citations", [])) - case.valid_doc_ids
    if invented:
        return False, f"{case.case_id}: fabricated citations {sorted(invented)}"
    return True, f"{case.case_id}: PASS"
```

✅ **Why this works:** Checking JSON structure and citation membership in Python costs zero API tokens and catches `100%` of fabricated citation IDs deterministically.

### Example 2: Production LLM-as-Judge Calibration (Cohen's Kappa κ + Position-Bias Swap)

Before trusting an LLM judge in Continuous Integration and Continuous Deployment (`CI/CD`), calibrate it against a human-labeled golden set using **Cohen's kappa** (`κ = (p_o - p_e) / (1 - p_e)`), which corrects raw percent agreement (`p_o`) for chance agreement (`p_e`). For pairwise comparisons, run both `(A, B)` and `(B, A)` orders to eliminate position bias.

```python
from collections import Counter


def cohens_kappa(human: list[str], judge: list[str]) -> float:
    """Compute Cohen's kappa agreement between human and LLM-judge labels."""
    if len(human) != len(judge) or not human:
        raise ValueError("Label lists must be non-empty and equal length.")
    n = len(human)
    p_o = sum(h == j for h, j in zip(human, judge)) / n
    h_counts, j_counts = Counter(human), Counter(judge)
    p_e = sum((h_counts[c] / n) * (j_counts[c] / n) for c in set(h_counts) | set(j_counts))
    return 1.0 if p_e == 1.0 else (p_o - p_e) / (1.0 - p_e)


def debiased_pairwise_winner(forward_pick: str, swapped_pick: str) -> str:
    """Return winner only if (A, B) and (B, A) passes agree; otherwise 'TIE'."""
    return forward_pick if forward_pick == swapped_pick else "TIE"


if __name__ == "__main__":
    human = ["PASS", "PASS", "FAIL", "PASS", "FAIL", "PASS", "FAIL", "PASS", "FAIL", "PASS"]
    judge = ["PASS", "PASS", "FAIL", "PASS", "FAIL", "PASS", "PASS", "PASS", "FAIL", "PASS"]
    print(f"Cohen's kappa = {cohens_kappa(human, judge):.3f} (target >= 0.70)")
    print("Swapped pair result (A vs B):", debiased_pairwise_winner("A", "B"))
```

✅ **Why this works:**
- Here, 9 of 10 labels match (`p_o = 0.90`), and chance agreement is `p_e = (0.6 × 0.7) + (0.4 × 0.3) = 0.54`. This gives `κ = (0.90 - 0.54) / (1 - 0.54) ≈ 0.783`, which is above the `0.70` calibration threshold.
- If a judge flips its preference from `"A"` to `"B"` when the presentation order is swapped, `debiased_pairwise_winner` returns `"TIE"` instead of letting position bias corrupt your benchmark.
- ⚠️ **Edge case:** Pin the exact judge model snapshot in `CI` so a silent alias update cannot shift κ over time.

**Judge response parsing rule:** Always verify `stop_reason == "end_turn"` and filter `content` for `block.type == "text"` before parsing (see [Domain 2](./D2-Applications-and-Integration.md) and [Domain 6](./D6-Prompt-and-Context-Engineering.md)). For evaluations specifically, never score truncated judge JSON (`stop_reason == "max_tokens"`) as `"FAIL"`—raise `max_tokens` and re-run—and route `"Unknown"` verdicts to human review instead of coercing them into `"PASS"` or `"FAIL"`.

### Example 3: Precision, Recall, and F1 for Guardrail & Classifier Evals

Use Python 3.12+ to evaluate a policy guardrail or classifier against human-labeled ground truth so false positives and false negatives are tracked explicitly:

```python
def classification_metrics(y_true: list[bool], y_pred: list[bool]) -> dict[str, float]:
    """Compute precision, recall, and F1 for binary classifier or guardrail evals."""
    if len(y_true) != len(y_pred) or not y_true:
        raise ValueError("Label lists must be non-empty and equal length.")
    tp = sum(t and p for t, p in zip(y_true, y_pred))
    fp = sum((not t) and p for t, p in zip(y_true, y_pred))
    fn = sum(t and (not p) for t, p in zip(y_true, y_pred))
    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) else 0.0
    return {"precision": round(precision, 3), "recall": round(recall, 3), "f1": round(f1, 3)}


if __name__ == "__main__":
    gold = [True, True, True, False, False, False, False, True]
    pred = [True, True, False, False, True, False, False, True]
    print(classification_metrics(gold, pred))  # {'precision': 0.75, 'recall': 0.75, 'f1': 0.75}
```

### Example 4: TypeScript Parity Snippet (`@anthropic-ai/sdk`)

If your evaluation harness runs in a Node/TypeScript service, keep the exact same two-stage pattern—deterministic schema/citation checks first, then a pinned fresh-instance judge:

<details>
<summary>TypeScript parity snippet (<code>@anthropic-ai/sdk</code>)</summary>

```typescript
import Anthropic from "@anthropic-ai/sdk";

const client = new Anthropic();

async function evalResponse(rawJson: string, validDocIds: Set<string>, question: string) {
  const parsed = JSON.parse(rawJson) as { answer: string; citations: string[] };
  const fabricated = parsed.citations.filter((id) => !validDocIds.has(id));
  if (fabricated.length > 0) {
    return { ok: false, reason: `Fabricated citations: ${fabricated.join(", ")}` };
  }
  const judge = await client.messages.create({
    model: "claude-haiku-5-5",
    // Size max_tokens generously so default adaptive thinking ("high" effort on 5.5) never truncates verdicts
    max_tokens: 16000,
    messages: [{ role: "user", content: `Grade Q: ${question}\nA: ${parsed.answer}\nReturn PASS or FAIL.` }],
  });
  if (judge.stop_reason !== "end_turn") {
    return { ok: false, reason: `Unscored: judge stopped with ${judge.stop_reason}` };
  }
  const textBlock = judge.content.find((b) => b.type === "text");
  const verdict = textBlock?.type === "text" ? textBlock.text : "";
  return { ok: verdict.trim().toUpperCase() === "PASS", reason: verdict.trim() };
}
```

</details>

### Example 5: Worked Trace Inspection (Isolating Integration vs. Model Failures)

When a production or `CI` eval fails, resist the urge to edit the `system` prompt immediately. Inspect the logged `JSON` execution trace first to isolate whether the defect occurred in your **integration layer** or in the **model's output**:

```json
{
  "trace_id": "tr_01J9X8K2",
  "user_query": "Can I get a refund on a digital license after 14 days?",
  "retrieved_chunks": [],
  "tool_use": {
    "name": "lookup_policy",
    "input": {"topic": "digital_refund"}
  },
  "tool_result": {"status": "ok", "doc_ids": []},
  "stop_reason": "end_turn",
  "model_output": "{\"decision\": \"approved\", \"citations\": [\"POL-99\"]}"
}
```

Walk through the trace in three deterministic steps before touching any prompt text:

1. **Check `retrieved_chunks` and `tool_result`:** Here, `retrieved_chunks` is `[]` and `tool_result.doc_ids` is `[]`. The retriever or `ACL` filter failed to supply the policy document, which is an **integration-layer failure**.
2. **Check `tool_use`:** The model *did* invoke `lookup_policy` with valid arguments (`"digital_refund"`), so tool selection and schema adherence are not the root cause.
3. **Check `stop_reason`:** `stop_reason` is `"end_turn"` (not `"max_tokens"`), so output truncation did not happen. The model also violated groundedness by inventing `"POL-99"`, yet rewriting the prompt alone cannot supply missing policy text. Fix the integration-layer retriever or `ACL` filter first. Then add a deterministic empty-context guard (`if not retrieved_chunks: return "not found"`).

Two additional high-yield traces from [Section 4.2](#42-failure-mode-diagnosis-isolating-integration-defects-from-model-errors) frequently masquerade as format or hallucination bugs when you only inspect final text:

**Trace A — `reasoning_extraction` refusal (HTTP `200`, empty `content`, parse error masquerading as `format_drift`; fix the prompt, no fallback model exists):**

```json
{
  "http_status": 200,
  "stop_reason": "refusal",
  "stop_details": {"type": "refusal", "category": "reasoning_extraction"},
  "content": [],
  "usage": {"input_tokens": 412, "output_tokens": 18}
}
```

**Trace B — Silent tool timeout returning `"{}"` with `is_error: false` and high `duration_ms` (looks like missing data or `hallucination`; fix timeout error reporting to `is_error: true`):**

```json
{
  "type": "tool_result",
  "tool_use_id": "toolu_01T8",
  "is_error": false,
  "duration_ms": 30012,
  "content": "{}"
}
```

### Hands-On Labs: Deterministic Gates, Judge Calibration, and Trace Debugging

Practice the Domain 4 evaluation and debugging workflows in the companion notebook (**Part 1 Step 1.1** runs a live fresh-instance LLM judge when `ANTHROPIC_API_KEY` is configured; **Part 2 Steps 2.1–2.11** run 100% offline at the end):

- **D4 Practice Lab: Golden Sets, Judge Calibration, Precision/Recall/F1 & `pass@k` vs. `pass^k`:** Open [D4-Eval-Testing-and-Debugging-Practice.ipynb](../Notebooks/D4-Eval-Testing-and-Debugging-Practice.ipynb). Prerequisites are Python 3.12+, `unittest`, and basic probability (`p^k`). In this lab, you will compute Cohen's κ, run a 2-pass structured LLM judge, classify integration versus model failures, calculate Precision, Recall, and F1, and verify `pass@4` versus `pass^4` divergence via `unittest`.

---

## 6. Decision Frameworks & Constraint-Flip Scenarios

With the concrete Python patterns and trace-inspection steps in place, use the decision table and constraint flips below to pick the right evaluation tier, consistency metric, and debugging fix under exam time pressure.

### Evaluation-Design Decision Framework

| Question | If YES -> Choose | If NO -> Choose |
|---|---|---|
| Can the property be verified with exact rules (JSON schema, required keys, tool args, citation IDs)? | Choose a **Tier 1 Deterministic `unittest`** check. | Proceed to semantic evaluation. |
| Is this a known-good production behavior that must never break on a `PR`? | Choose a **Regression Eval** (`~100%` gate). | Choose a **Capability Eval** for headroom tracking. |
| Does an automated workflow or customer see only **one** live run? | Choose **`pass^k`** (`p^k`). | Choose **`pass@k`** (`1 - (1 - p)^k`). |
| Are you evaluating open-ended prose or rubric quality? | Choose a **Pinned LLM-as-Judge calibrated with `κ >= 0.70` on a held-out set**. | Choose a Tier 1 deterministic grader. |

### Constraint-Flip Scenarios: How Stakes, Tolerance, or Workload Flips the Eval Metric

1. **Flip 1 — Coding Exploration to Production Support:**
   Suppose an internal developer tool uses `pass@5`, where an engineer picks from 5 generated patches. If you turn it into an automated self-healing bot with no human selector, **flip the release metric from `pass@k` to `pass^k`**. That gates every automated run for consistency.
2. **Flip 2 — Format Drift Under `stop_reason == "max_tokens"`:**
   *If* a trace shows `Format Drift` with `stop_reason == "max_tokens"` instead of `"end_turn"`, **do not rewrite the JSON prompt**. Instead, increase `max_tokens` and enforce structured output (see [Domain 2](./D2-Applications-and-Integration.md) and [Domain 6](./D6-Prompt-and-Context-Engineering.md)).
3. **Flip 3 — Pairwise Judge Position Bias:**
   Suppose human calibration shows your pairwise LLM judge picks Option A `78%` of the time regardless of quality. Do not trust single-order scoring. **Swap A/B order across two passes** and require agreement, or score independently against a rubric.
4. **Flip 4 — Hallucination With `retrieved_chunks == []`:**
   *If* a `RAG` trace shows fabricated answers while `retrieved_chunks == []`, **do not tweak the prompt**. Fix the broken retriever or `ACL` filter in the integration layer. Then add a deterministic empty-context guard.

### Exam-Day Scenario-to-Action Triage

| Exam Scenario Clue | Exact `v1.1` Engineering Direction |
|---|---|
| Automated single-run workflow requires consistent success. | Gate releases on **`pass^k`** (`p^k`), not `pass@k`. |
| Coding assistant where a human picks 1 of 5 candidate patches. | Measure headroom with **`pass@k`** (`1 - (1 - p)^k`). |
| Known-good production behavior must never break on a `PR`. | Add a **Regression Eval** (`~100%` pass gate) to the golden set. |
| LLM-as-judge disagrees with human reviewers (`κ < 0.70`). | Refine the rubric, add boundary anchors, and **re-calibrate against human labels**. |
| Pairwise judge favors Option A `78%` of the time. | **Swap A/B order across two passes** (or use independent rubric scoring). |
| `Format Drift` appears with `stop_reason == "max_tokens"`. | **Increase `max_tokens`** and use structured output; do not rewrite prompt prose first. |
| Hallucination occurs while `retrieved_chunks == []`. | Fix the **integration-layer retriever / `ACL` filter** and add an empty-context guard. |
| Exact JSON keys, types, or citation IDs must be verified. | Use a **Tier 1 Deterministic `unittest`** check before any LLM-as-judge. |
| Model snapshot or parameter (`effort`, `thinking`, `keep`, schema) changed. | Change **one variable at a time**, clean any `400` legacy parameters, and re-run **golden + per-slice regression evals** before promotion. |
| Production call fails with **`HTTP 404 not_found_error`** on a retired model. | **Never retry `404` or swap blindly**—select an active dated replacement, remove `budget_tokens`/`temperature`, run **golden + slice evals**, and cut over cleanly. |

---

## 7. Failure Modes & Troubleshooting

When an evaluation gate fails or live production metrics degrade, map the observed symptom to the exact trace evidence below so you fix the root cause instead of falling for a prompt-engineering distractor.

- **`RAG` bot fabricates answers while the trace shows `retrieved_chunks == []`:**
  - *Likely cause:* The pipeline has a broken `ACL` filter, `top_k=0`, or a stale vector index.
  - *Evidence to inspect:* Inspect the integration trace, specifically `retrieved_chunks` and the retriever query logs.
  - *Correct diagnosis:* This is an **integration-layer failure** because empty context was supplied to the model.
  - *Recommended fix:* Fix the retriever or `ACL` pipeline and short-circuit with `"not found"` when `retrieved_chunks` is empty.
  - *Exam trap:* Avoid adding `"NEVER HALLUCINATE"` to the `system` prompt, because prompt instructions cannot supply documents that the retriever never fetched.
- **`CI` eval gate passes even though citations point to non-existent document IDs:**
  - *Likely cause:* The eval suite only checks for non-empty `"citations"` or relies on a permissive LLM judge.
  - *Evidence to inspect:* Compare the Tier 1 test assertions against `valid_doc_ids`.
  - *Correct diagnosis:* The suite is missing a **deterministic Tier 1 citation-ID check**.
  - *Recommended fix:* Add a `unittest` assertion verifying that `cited_ids <= retrieved_doc_ids`.
  - *Exam trap:* Avoid delegating deterministic ID checks to an LLM judge, because an LLM judge costs tokens, adds latency, and can still miss subtle ID mismatches that a set comparison catches with `100%` precision.
- **Customer-facing refund bot fails 40% of live runs despite `pass@5 = 99%`:**
  - *Likely cause:* The team gated the release on `pass@5` (since `p = 0.60` gives `1 - 0.4^5 = 99%`).
  - *Evidence to inspect:* Compare the per-run pass rate (`p`) against `pass^5` (`p^5 = 7.8%`).
  - *Correct diagnosis:* The team chose the wrong consistency metric for single-shot live users.
  - *Recommended fix:* Gate customer-facing automation on **`pass^k`** and raise per-run reliability.
  - *Exam trap:* Avoid reporting `pass@5` for a workflow without human selection, because `pass@5` only measures whether at least one of five tries works and masks the high failure rate that live single-attempt users experience.
- **LLM judge scores shift suddenly without any prompt or code change:**
  - *Likely cause:* The judge used an unpinned moving model alias such as `claude-sonnet-latest`.
  - *Evidence to inspect:* Inspect the judge configuration model string and the historical κ trend.
  - *Correct diagnosis:* This is **judge drift** caused by an unpinned model update.
  - *Recommended fix:* **Pin the judge model snapshot** and re-run human κ calibration.
  - *Exam trap:* Avoid assuming LLM judge behavior is static across unpinned aliases, because silent model updates behind a moving alias can shift scoring thresholds without any change to your code.
- **Output JSON is truncated before the closing `}`:**
  - *Likely cause:* The `max_tokens` limit is too low for the response length.
  - *Evidence to inspect:* Check whether `stop_reason == "max_tokens"` appears in the API trace.
  - *Correct diagnosis:* This is **truncation (`max_tokens`)**, not prompt ambiguity.
  - *Recommended fix:* Increase `max_tokens` and enforce structured output ([Domain 2](./D2-Applications-and-Integration.md)).
  - *Exam trap:* Avoid rewriting JSON instructions when `stop_reason == "max_tokens"`, because the model already followed the format until the output token budget cut off the response mid-object.
- **Pass rate looks `100%` in dev, then collapses in production:**
  - *Likely cause:* The team is **evaluating with too few examples** (for example, 5–10 cherry-picked prompts).
  - *Evidence to inspect:* Inspect the sample size `n` and the confidence interval width.
  - *Correct diagnosis:* The evaluation suffers from insufficient statistical power and missing edge or adversarial cases.
  - *Recommended fix:* Expand the golden set (`n >= 50`–`100+`) stratified across happy-path, edge, and adversarial cases.
  - *Exam trap:* Avoid shipping a prompt edit after testing only 5 happy-path examples, because a single failure at `n = 5` swings accuracy by 20 percentage points and hides edge-case regressions.
- **Using only average scores hides severe failures on critical cases:**
  - *Likely cause:* The team is reporting a single global mean across heterogeneous tasks.
  - *Evidence to inspect:* Inspect per-slice pass rates across happy-path, edge-case, adversarial/canary, and high-risk workflows.
  - *Correct diagnosis:* The aggregate average masks a localized slice regression.
  - *Recommended fix:* Report **slice-level metrics**, enforce minimum pass-rate gates per critical slice, and keep a continuous **5–10% stratified human audit** running across cohorts.
  - *Exam trap:* Avoid shipping a prompt or model upgrade solely because the overall average rose, because Simpson's Paradox can hide a severe regression in a smaller, high-stakes user cohort.
- **`inconsistent_output` appears across classification runs or model upgrades, or `temperature=0` triggers `HTTP 400`:**
  - *Likely cause:* The deployment uses a moving model alias, has underspecified label boundaries on overlapping inputs, or passes legacy `temperature=0` to a `4.7+` or `5.x` model.
  - *Evidence to inspect:* Inspect the configured model snapshot string, `HTTP 400 invalid_request_error` logs, and disagreement cases in the human-labeled golden set.
  - *Correct diagnosis:* This is **`inconsistent_output`** caused by an unpinned alias, ambiguous rubric boundaries, or unsupported sampling parameters.
  - *Recommended fix:* Pin dated model snapshots, clarify label boundaries with few-shot rubric examples, and pair `output_config.effort` with deterministic property checks—never pass `temperature`, which returns `HTTP 400` on `4.7+` and `5.x` models.
  - *Exam trap:* Avoid passing `temperature=0` on `4.7+` or `5.x` models or attempting to majority-vote ambiguous labels instead of tightening label definitions.
- **`under_acting` on turn 2 or `format_drift` on formatted currency (`"1,840.50"` becomes `1.0`):**
  - *Likely cause:* The application harness omitted `tools` on follow-up turns, or a downstream parser executed `.split(",")[0]` before schema validation.
  - *Evidence to inspect:* Inspect the turn-2 request payload's `tools` array and the numeric parsing helper consuming model output.
  - *Correct diagnosis:* Both are integration-layer defects (`under_acting` from dropped turn-2 tools and `format_drift` from comma-unsafe parsing) rather than prompt failures.
  - *Recommended fix:* Pass the full `tools` list on every turn and normalize formatted numbers or enforce numeric fields via `output_config.format` before casting to `float`.
  - *Exam trap:* Avoid rewriting tool descriptions or `system` prompts before verifying that turn-2 `tools` was actually sent and that `.split(",")[0]` is not corrupting `"1,840.50"` into `1.0`.
- **Response shows empty thinking blocks alongside unexpectedly high output-token bills:**
  - *Likely cause:* Thinking display is omitted by default on the active model or configuration, so reasoning tokens are still generated and billed as output tokens even though the thinking block text is empty.
  - *Evidence to inspect:* Inspect `usage.output_tokens` relative to the short visible `text` block, and check `thinking.display` in the request payload.
  - *Correct diagnosis:* Thinking tokens are being billed without visible reasoning summaries.
  - *Recommended fix:* Set `thinking={"type": "adaptive", "display": "summarized"}` when debugging so reasoning summaries appear in the trace, or lower `output_config.effort` if deep reasoning is unnecessary.
  - *Exam trap:* Avoid assuming an empty thinking block means zero thinking tokens were billed, because omitted thinking still charges full output-token rates.
- **Eval score rises while customer escalations increase:**
  - *Likely cause:* The team is **optimizing for a metric that does not represent business quality (Goodhart's Law)**.
  - *Evidence to inspect:* Check the correlation between the proxy metric (such as length, Recall-Oriented Understudy for Gisting Evaluation (`ROUGE`), or an uncalibrated judge) and human Customer Satisfaction (`CSAT`) or resolution rates.
  - *Correct diagnosis:* This is metric gaming or a proxy-objective mismatch.
  - *Recommended fix:* Tie release gates to business-aligned rubrics, `Precision`/`Recall`, and human spot-checks.
  - *Exam trap:* Avoid tuning prompts to maximize a proxy score without validating real user outcomes, because optimizing an uncalibrated proxy such as verbosity or `ROUGE` often degrades actual task resolution.

---

## 8. What Candidates Commonly Confuse

These pairs are unique to Domain 4 evaluation engineering (for `pass@k` vs. `pass^k`, `Precision` vs. `Recall`, `Outcome` vs. `Transcript`, Simpson's Paradox, and same-chat vs. fresh-instance judge, see [Exam Distractors & Lookalikes](../Cheat-Sheets/Exam-Distractors-and-Lookalikes.md#domain-4-eval-testing--debugging-10)):

| Concept A | Concept B | Difference | How to identify in a scenario | Memory aid |
|---|---|---|---|---|
| **Regression Eval** | **Capability Eval** | Regression evals guard a known-good baseline (`~100%` gate), whereas capability evals measure headroom on harder tasks (`60%–80%`). | Look for phrases such as *"must not break existing behavior on PR"* versus *"benchmark stretch goals."* | Regression evals protect your `~100%` baseline floor, while capability evals measure headroom on harder tasks. |
| **Integration-Layer Bug** | **Model-Output Bug** | An integration bug involves wrong or empty context, a dropped `tool_result`, or a low `max_tokens` limit, whereas a model bug occurs when the model hallucinates despite valid context. | Inspect `retrieved_chunks`, `stop_reason`, and `messages` before blaming the model. | Always inspect the trace payload and retrieved context before editing the prompt. |
| **Tier 1 Deterministic Check** | **Tier 3 LLM-as-Judge** | Tier 1 verifies exact rules (JSON, keys, citation IDs) in `unittest`, whereas Tier 3 grades open-ended semantics. | Ask whether Python can assert the rule with `100%` precision, and use Tier 1 whenever it can. | Run fast deterministic checks first, and reserve LLM-as-judge grading for open-ended quality. |
| **Cohen's κ** | **Raw % Agreement** | Raw agreement ignores chance agreement (for example, on imbalanced `90% PASS` sets), whereas κ adjusts for chance. | Look for scenarios that describe calibrating a judge against a human-labeled golden set. | Cohen's κ measures judge-to-human agreement after removing agreements that happen by pure chance. |

### 8.1 4-Step MCQ Decision Process

1. **Identify the evaluation or failure goal:** Determine whether the question asks how to **design an eval** (`pass@k` vs. `pass^k`, Tier 1 vs. Judge, calibration) or **diagnose a failing trace**.
2. **Isolate integration vs. model origin:** Inspect `retrieved_chunks`, `stop_reason`, and `messages` before blaming the model or rewriting prompts.
3. **Select the cause-level fix:** Fix broken retrievers, `max_tokens` truncation, or judge position bias at their source rather than patching symptoms.
4. **Verify metric alignment:** Confirm that automated production flows gate on `pass^k`, regressions gate at `~100%`, and judges calibrate with `κ >= 0.70`.

### 8.2 Common Mistakes That Cost Marks

1. **`pass@k` is not `pass^k`:** `pass@k` measures whether *at least one* of `k` tries works; `pass^k` measures whether *all* `k` tries succeed reliably.
2. **Raw percent agreement hides chance agreement:** Always use Cohen's `κ` (`>= 0.70`) when calibrating an LLM judge on imbalanced datasets.
3. **Do not rewrite prompts for integration bugs:** Empty `retrieved_chunks`, dropped `tool_result` blocks, and `max_tokens` truncation are integration-layer fixes.
4. **Run deterministic checks before LLM-as-judge:** Schema, key, and citation-ID checks belong in fast Tier 1 `unittest` assertions.
5. **Pairwise judges suffer from position bias:** Always swap A/B order across passes or switch to calibrated rubric scoring.
6. **Instrument before guessing fixes for truncated replies:** When logs only keep final text, record `stop_reason`, `usage`, `request_id`, and any Server-Sent Events (`SSE`) `error` event first to distinguish `max_tokens`, `refusal`, stream errors, and dropped connections.

**Quick Exam-Trap Pairs (`✗` vs. `✓`):**
- ✗ Trusting raw agreement on an imbalanced judge set. → ✓ Check failure catch rate and Cohen's `κ >= 0.70` on a held-out set.
- ✗ Setting `max_tokens=256` on a `5.5` LLM judge. → ✓ Size `max_tokens` generously (e.g., `16000`) so default adaptive thinking does not truncate verdicts.
- ✗ Retrying or falling back on `stop_details.category == "reasoning_extraction"`. → ✓ Fix the prompt (remove full step-by-step reasoning requests).
- ✗ Ignoring `is_error: false` on a timed-out `"{}"` tool response. → ✓ Inspect `content`, `is_error`, and `duration` together, and return `is_error: true` on timeouts.

### 8.3 Split-Pane Exam Drills (Bug-Hunt Code + Dense-Prose Option Diff)

#### Drill A — 32-Line Multi-Bug Eval & Trace Walkthrough

You are reviewing an automated Continuous Integration (`CI`) evaluation harness for an autonomous vendor-payment router built on `claude-sonnet-5-5` with Retrieval-Augmented Generation (`RAG`) policy lookup. Read the 32-line Python harness below and identify all **five** distinct evaluation, API, and parsing defects before opening the answer key.

```python
def evaluate_payment_router(client, traces: list[dict], tuning_set: list[dict], p_trial: float) -> dict:
    passed_outcomes = 0
    for trace in traces:
        # Check 1: parse extracted invoice amount
        parsed_amount = float(trace["raw_amount"].split(",")[0])
        if parsed_amount <= 0:
            continue
        # Check 2: require exact tool-call transcript order
        if trace["tool_calls"] != ["lookup_policy", "verify_vendor", "route_payment"]:
            continue
        if trace["final_db_status"] == "ROUTED":
            passed_outcomes += 1
        else:
            trace["action"] = "rewrite_system_prompt"
    # Check 3: release reliability gate for autonomous router
    release_reliability = 1.0 - (1.0 - p_trial) ** 4
    # Check 4: calibrate pairwise judge on tuning_set
    judge_matches = 0
    for item in tuning_set:
        resp = client.messages.create(
            model="claude-sonnet-latest",
            max_tokens=64,
            temperature=0,
            messages=[{"role": "user", "content": f"Pick better A or B:\nA:{item['a']}\nB:{item['b']}"}],
        )
        if resp.content[0].text.strip() == item["human_pick"]:
            judge_matches += 1
    return {
        "pass_count": passed_outcomes,
        "release_reliability": release_reliability,
        "judge_agreement": judge_matches / len(tuning_set),
    }
```

<details>
<summary>Reveal Bug-Hunt Answer Key (5 Defects & Exact Fixes)</summary>

1. **Line 5 — Comma-unsafe numeric parsing (`format_drift` at the integration parser):** Calling `float(trace["raw_amount"].split(",")[0])` turns `"1,840.50"` into `1.0` before any schema check runs. **Fix:** Enforce a numeric field via `output_config.format` (or strip thousands separators and validate with `Decimal` after JSON schema checks) instead of splitting on commas.
2. **Lines 8–10 — Grading `Transcript` exact sequence instead of final `Outcome`:** Requiring `trace["tool_calls"] == ["lookup_policy", "verify_vendor", "route_payment"]` penalizes valid alternative tool-call orders (for instance, calling `verify_vendor` first). **Fix:** Grade the final database `Outcome` (`final_db_status` and ledger invariants), reserving `Transcript` order assertions only for mandatory compliance invariants.
3. **Lines 13–14 — Skipping integration-layer isolation before rewriting prompts:** Marking every non-routed trace as `"rewrite_system_prompt"` skips checking `trace["retrieved_chunks"] == []`, omitted turn-2 `tools`, and `stop_reason == "max_tokens"`. **Fix:** Inspect `retrieved_chunks`, turn-2 `tools`, and `stop_reason` first so integration bugs are resolved before editing prompt prose.
4. **Line 16 — Measuring `pass@4` instead of `pass^4` for an autonomous router:** `1.0 - (1.0 - p_trial) ** 4` computes `pass@4`, which assumes a human picks 1 winning attempt out of 4. **Fix:** Gate an unattended autonomous payment router on **`pass^4`** (`p_trial ** 4`), because every live run must succeed.
5. **Lines 18–27 and 31 — Uncalibrated, position-biased, non-pinned judge plus `temperature=0` `HTTP 400`:** This block evaluates on `tuning_set` instead of a **held-out** human-labeled set, reports raw percent agreement instead of **Cohen's kappa (`κ >= 0.70`)**, omits a two-pass **`A`/`B` position-swap**, uses an unpinned moving alias (`claude-sonnet-latest`), reads `resp.content[0].text` without checking `stop_reason == "end_turn"` or `block.type == "text"`, and sends `temperature=0` (which returns **`HTTP 400`** on `4.7+` and `5.x` models). **Fix:** Pin a dated model snapshot, omit `temperature` (steer with `output_config={"effort": "low"}`), run both `(A, B)` and `(B, A)` passes on a held-out set, and verify `κ >= 0.70`.

</details>

#### Drill B — Dense-Prose Option-Diff Elimination

**Left-Pane CI Evaluation Brief:** An enterprise tax-compliance assistant built on `claude-sonnet-5-5` runs unattended to classify multi-jurisdiction filings and cite retrieved tax rules. After a vector-index migration, `CI` telemetry reports: (1) `98%` overall accuracy across a `500`-item benchmark, masking a `38%` failure rate on a `40`-item foreign-currency rare cohort; (2) `pass@5 = 0.94` alongside `pass^5 = 0.42` for the automated single-run workflow; and (3) `40%` of valid queries returning `"not found"` with `retrieved_chunks == []` in logged traces. Which remediation plan addresses every observed defect without violating platform or evaluation constraints?

- **A.** Maintain the `98%` overall accuracy release gate because the global mean exceeds the `95%` production floor, keep gating the automated workflow on `pass@5 = 0.94`, and append `"NEVER ABSTAIN ON VALID QUERIES"` to the `system` prompt so Claude answers from parametric tax knowledge whenever `retrieved_chunks` is empty after the migration.
- **B.** Require slice-level pass gates alongside a continuous `5–10%` stratified human audit to catch Simpson's Paradox on the `40`-item cohort, switch the release gate from `pass@5` to `pass^5` for unattended single-shot execution, and repair the migrated retriever index and Access Control List (`ACL`) pipeline while adding a deterministic `if not retrieved_chunks: return "not found"` guard.
- **C.** Pin `claude-sonnet-5-5` with `temperature=0` to raise `pass^5` from `0.42` to above `0.95`, keep an LLM-as-judge tuned against the `500`-item benchmark without held-out validation or `A`/`B` position swapping, and add few-shot tax examples to the `system` prompt so Claude infers missing policy citations when `retrieved_chunks == []`.
- **D.** Enforce exact `Transcript` tool-call sequence matching across all `500` items so alternative lookup paths fail immediately, disable human audits once global accuracy hits `98%`, and convert `"not found"` empty-retrieval failures into prompt-revision tasks scored by the same chat session that generated the original reply.

<details>
<summary>Reveal Mechanism-Diff Walkthrough & Option Rationales</summary>

- **Domain & Main Topic:** Domain 4 (`Eval, Testing, and Debugging`) — Simpson's Paradox (`5–10%` stratified audits), `pass^k` vs. `pass@k`, and integration-layer isolation (`retrieved_chunks == []`).

| Option | Operative Layer & Metric | Violated Binding Constraint |
|---|---|---|
| **A** | Global `98%` mean, `pass@5`, prompt edit | Ignores Simpson's Paradox (`38%` rare-cohort failure), misapplies `pass@5` to an unattended workflow, and edits prompts for an empty-retrieval (`retrieved_chunks == []`) integration bug. |
| **B** | Slice gates, `5–10%` audit, `pass^5`, retriever fix, and empty guard | **None — satisfies all constraints.** |
| **C** | `temperature=0` on `5.x`, unswapped tuning-set judge, few-shot hallucination | Triggers **`HTTP 400`** (`temperature` on `4.7+`/`5.x`), omits held-out `κ >= 0.70` and `A`/`B` swap, and asks the model to guess missing chunks. |
| **D** | Exact `Transcript` match, no audits, same-chat self-review | Penalizes valid alternative tool paths (instead of grading `Outcome`), drops `5–10%` stratified audits, and introduces same-chat confirmation bias instead of fresh-instance review. |

- **Correct Answer:** **`B`**
- **Why Correct:** Option `B` fixes each root cause at the right layer. Slice-level gates plus a continuous `5–10%` stratified human audit prevent Simpson's Paradox from hiding the `38%` foreign-currency failure rate inside a `98%` mean; switching to `pass^5` aligns the release gate with unattended single-run reliability (`0.42` fails the gate); and fixing the migrated vector index/`ACL` filter plus adding a deterministic empty-context guard resolves the `40%` `retrieved_chunks == []` failures at the integration layer.
- **Why Other Options Are Incorrect:**
  - **A:** Shipping on a `98%` global mean and `pass@5 = 0.94` ignores both the `38%` rare-cohort regression and the `0.42` single-run reliability (`pass^5`), while instructing Claude never to abstain when `retrieved_chunks == []` induces fabricated policy answers instead of fixing the broken index.
  - **C:** Passing `temperature=0` on `claude-sonnet-5-5` fails immediately with `HTTP 400` (`4.7+`/`5.x` reject sampling parameters), skipping held-out `κ >= 0.70` calibration and `A`/`B` position swapping leaves judge bias unchecked, and few-shot examples cannot supply missing retrieved documents.
  - **D:** Asserting exact `Transcript` sequences breaks valid alternative tool orders instead of grading the final `Outcome`, disabling human audits hides cohort regressions, and grading or reviewing in the same chat session creates self-confirmation bias while ignoring the broken retriever.
- **When to Pick Which (Exam Hint):** Whenever a dense-prose scenario pairs a high aggregate accuracy (`98%`) with a failing subgroup, a wide `pass@k` versus `pass^k` gap, and `retrieved_chunks == []`, eliminate every option that tweaks prompts, cites `pass@k` for autonomous runs, or passes `temperature=0` on `4.7+`/`5.x`, and select the option that combines **slice gates, `5–10%` stratified audits, `pass^k`, and integration-layer retriever repair**.

</details>

---

## 9. Active Recall, Flashcards & Teach-Back Prompts

🧠 **Active Recall Check:** Answer these **before** checking the answer key below.

1. **Flashcard 1:** If a single agent run succeeds with probability `p = 0.80`, what are `pass@5` and `pass^5` (rounded to two decimal places)? Which one matters for a customer-facing automated refund bot?
2. **Flashcard 2:** Name the four classic LLM-as-judge biases/failure modes and one mitigation for each.
3. **Scenario Prompt:** A `RAG` question-answering service starts inventing policy numbers in production. You inspect the trace and see `retrieved_chunks == []` for all failing requests. Should you rewrite the `system` prompt or fix another layer? Explain why.
4. **Teach-Back Prompt:** Explain in 2–3 plain sentences why a `CI/CD` pipeline should run deterministic `unittest` checks (Tier 1) before calling an LLM-as-judge (Tier 3).
5. **Debug Prompt:** A trace shows `Format Drift` (truncated JSON missing its closing `}`) alongside `stop_reason == "max_tokens"`. What is the exact fix?

### Active Recall Answer Key

1. **Answer 1:** `pass@5` = `1 - 0.20^5` = **`99.97%`**; `pass^5` = `0.80^5` = **`32.77%`**. A customer-facing automated refund bot must gate on **`pass^k`** because each live customer only gets one attempt.
2. **Answer 2:** Mitigate **position bias** by swapping A/B order across two passes. Mitigate **verbosity bias** by adding explicit conciseness rubric criteria. Mitigate **self-preference bias** with an independent judge model or blinded scoring. Finally, prevent **judge drift** by pinning the judge model snapshot and re-checking Cohen's κ.
3. **Answer 3:** Fix the **integration/retrieval layer** (for example, the broken `ACL` filter or `top_k` query) and add a deterministic empty-context guard. Rewriting the `system` prompt cannot supply missing documents when `retrieved_chunks == []`.
4. **Answer 4:** Deterministic `unittest` checks verify exact structural invariants (valid JSON, required keys, valid citation IDs) in milliseconds at zero API cost. Running them first catches objective failures immediately and avoids wasting LLM-judge tokens on broken payloads.
5. **Answer 5:** Increase **`max_tokens`** (and enforce structured output with `output_config={"format": ...}` or `.parse()`) rather than rewriting the prompt, because `stop_reason == "max_tokens"` proves the response was cut off by the output budget rather than malformed by prompt ambiguity.

---

## 10. Mastery Checklist & Remediation

- [ ] ✅ **Layered Eval Design:** I separate **regression evals** (near `100%` gate) from **capability evals** (headroom tracking) and run Tier 1 deterministic `unittest` checks before Tier 3 LLM judges. *(If missed, review [Section 4.1](#41-evaluation-design-tiered-checks-passk-vs-passk-and-judge-calibration) and [Section 5](#5-progressive-worked-examples-python-312).)*
- [ ] ✅ **Judge Calibration:** I calibrate LLM-as-judge rubrics against human labels using **Cohen's κ**, pin the judge model snapshot, and mitigate position, verbosity, and self-preference biases. *(If missed, review [Section 4.1](#41-evaluation-design-tiered-checks-passk-vs-passk-and-judge-calibration) and [Section 5](#5-progressive-worked-examples-python-312).)*
- [ ] ✅ **Consistency Metrics:** I know the exact formulas and use cases for **`pass@k`** (at least 1 of `k`) vs. **`pass^k`** (all `k` succeed). *(If missed, review [Section 4.1](#41-evaluation-design-tiered-checks-passk-vs-passk-and-judge-calibration) and [Section 6](#6-decision-frameworks--constraint-flip-scenarios).)*
- [ ] ✅ **Layer Isolation:** I isolate integration-layer bugs (empty retrieval, stream/`max_tokens` truncation, missing schema) from model-output bugs using the execution trace before editing prompts. *(If missed, review [Section 4.2](#42-failure-mode-diagnosis-isolating-integration-defects-from-model-errors) and [Section 7](#7-failure-modes--troubleshooting).)*

> **Timed `D4` Debugging Practice:** Test your split-pane trace diagnosis, metric selection (`pass^k` vs. `pass@k`), and `inconsistent_output` triage under exam timing in [Mock-Exam-12](../Mock-Exams/Mock-Exam-12-Full-Length-Split-Pane-Sim.md), [Mock-Exam-14](../Mock-Exams/Mock-Exam-14-Verbose-Reading-Pressure-Hard.md), and [Mock-Exam-11](../Mock-Exams/Mock-Exam-11-Split-Pane-Code-Prose-Hard.md), as well as [Comparison-Matrices.md](../Cheat-Sheets/Comparison-Matrices.md) (#3–#4), [Question-Analysis-Framework.md](../Scenario-Bank/Question-Analysis-Framework.md), and [Mock-Exam-9](../Mock-Exams/Mock-Exam-9-Troubleshooting-Hard.md), [Mock-Exam-10](../Mock-Exams/Mock-Exam-10-Shared-Scenarios-Hard.md), and [Mock-Exam-13](../Mock-Exams/Mock-Exam-13-Dec-2026-Deep-Scenarios-Hard.md).

---

## 11. Sources & Version Notes

*Verified against `RESEARCH/SOURCE-LEDGER.md` and `Exam-Blueprint.md` (`CCDV-F v1.1`) on `2026-12-01`.*

- [CCDV-F Exam Blueprint](../Exam-Blueprint.md) — Domain 4 (`10%`, ~6 scored items) covering `Evaluation Design` and `Failure-Mode Diagnosis`.
- [Claude Prompting Best Practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices) & [Structured Outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs) — Cover prompt structure, schema enforcement, and evaluation guidance.
- [Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) & [Building Effective Agents](https://www.anthropic.com/engineering/building-effective-agents) — Cover agentic evaluation metrics (`pass@k` vs. `pass^k`), deterministic graders, and calibrated LLM judges.
- **Domain courses:** *Building with the Claude API* (Prompt Evaluation Workflows & Automated Grading modules — [Claude Academy](https://academy.claude.com/courses/building-with-the-claude-api) · [Skilljar](https://anthropic-partners.skilljar.com/claude-with-the-anthropic-api)), *The AI-native SDLC playbook* ([Skilljar](https://anthropic-partners.skilljar.com/the-ai-native-sdlc-playbook)), *Claude on Google Cloud* (Prompt Evaluation modules — [Claude Academy](https://academy.claude.com/courses/claude-with-google-cloud-s-vertex-ai) · [Skilljar](https://anthropic-partners.skilljar.com/claude-with-google-vertex)), and partner-gated `CCDV-F` prep on [Anthropic Partner Academy](https://anthropic-partners.skilljar.com/).
- **Best practices:** Compute Cohen's `κ >= 0.70` on human-labeled golden sets, pin judge model snapshots, and isolate integration-layer failures before making prompt edits.
