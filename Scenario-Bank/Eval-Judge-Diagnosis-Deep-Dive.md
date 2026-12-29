# 🧪 Deep-Dive Scenario: Evaluation, LLM-as-Judge & Failure Diagnosis (`CCDV-F v1.1`)

> 🔗 **Cross-Domain Synthesis:** Connects **Domain 4 (`D4.1`–`D4.2`, `10%`)** and **Domain 5 (`D5.2`: Release Planning)**—combining `pass^k` reliability gates, human-calibrated Large Language Model (`LLM`)-as-a-judge checks, pairwise order swapping, and model-upgrade regression detection.

---

## 1. The Big Picture (In Plain English)

Deploying a prompt edit or upgrading Claude models without a calibrated evaluation suite is flying blind. On `CCDV-F v1.1`, Domain 4 tests two engineering habits: **measuring quality without fooling yourself** (`D4.1`), and **pinpointing whether a production failure came from your Python integration code or from the model** (`D4.2`).

**Everyday Analogy — A Calibrated Kitchen Scale vs. Eyeballing Portions:**
An uncalibrated `LLM`-as-judge is like a scale you never zeroed against a known 1-kilogram weight (`human-labeled golden set`). Worse, if you only check the *average* score across 1,000 shipments (`98% overall accuracy`), you miss that every fragile glass shipment (`rare cohort`) arrived broken—a classic trap known as **Simpson's Paradox**.

- **Domains Tested (`CCDV-F v1.1`):**
  - **Domain 4 (`10%`):** `D4.1` (Golden sets, deterministic checks vs. `LLM`-as-judge, human calibration, `pass^k` vs. `pass@k`, stratified audits), `D4.2` (Failure-mode diagnosis: integration layer vs. model layer)
  - **Domain 5 (`12%`):** `D5.2` (Model release regression planning)

---

## 2. Core Terminology & Study-Guide Anchor

Before diving into the synthesis flow, review the foundational definitions, deterministic-check tiers, and integration triage tables in:
- [D4 Study Guide](../Domain-Study-Guides/D4-Eval-Testing-and-Debugging.md) — `pass^k` vs. `pass@k`, human calibration, stratified audits, and integration-vs-model triage.
- [D5 Study Guide](../Domain-Study-Guides/D5-Model-Selection-and-Optimization.md) — Model release regression gates (`D5.2`).
- [Quick-Reference.md](../Cheat-Sheets/Quick-Reference.md) — Fast exam-day thresholds and parameter rules.
- [Scenarios.md](./Scenarios.md) — Core single-domain scenarios `S12` (`D4.1`), `S13` (`D4.2`), and `S14` (`D5.1`).

---

## 3. How the System Works (Failure Isolation & Eval Pipeline)

```mermaid
---
config:
  fontFamily: "Arial, sans-serif"
  flowchart:
    padding: 16
---
flowchart TD
    Fail["Observed Production Failure"] --> Layer{"Where did it fail?"}
    Layer -->|"400 error, blank SSE,\nmissing tool_result,\nschema forbids null"| Integ["Integration Layer Bug\n(Fix Python code / schema;\nnever blame model tier)"]
    Integ --> Gate
    Layer -->|"Refusal, hallucination,\nformat drift, under-acting"| Model["Model / Prompt Layer\n(Revise prompt, add examples,\nor add grounding)"]
    Model --> Gate["Run Golden-Set Eval\n(Deterministic Checks\n+ Calibrated LLM Judge)"]
    Gate --> Rel{"Production SLA?"}
    Rel -->|"Must succeed every run"| PassHat["Measure pass^k\n+ Stratified Audit"]
    Rel -->|"Exploratory best-of-k"| PassAt["Measure pass@k"]
```

1. **Isolate the layer first (`D4.2`).** Start every production investigation by checking your integration layer, including Hypertext Transfer Protocol (`HTTP`) status codes, Server-Sent Events (`SSE`) stream termination, `tool_result` block pairing, and JavaScript Object Notation (`JSON`) schema nullability. This works because integration defects fail deterministically with clear signals that point directly to your Python code or schema definition rather than to model reasoning. If you skip this step and jump straight to editing prompts or upgrading to a larger model tier, you will waste budget and time while the same `HTTP 400` rejection, blank stream, or forced fabrication keeps happening in production.
2. **Run deterministic assertions before any judge (`D4.1`).** Execute fast, exact Python checks first to validate `JSON` syntax, arithmetic totals, required fields, and database citation identifiers, and save `LLM`-as-a-judge evaluations strictly for open-ended semantic quality with an explicit `"UNKNOWN"` escape hatch. This works because deterministic assertions are cheap, repeatable, and exact, while allowing an `"UNKNOWN"` option stops the judge from guessing when a test case is ambiguous. The classic exam trap is paying an `LLM` judge to check facts that Python can verify reliably, or forcing a binary pass-or-fail verdict that injects noisy false positives and false negatives into your scores.
3. **Calibrate and debias the judge (`D4.1`).** Before trusting an `LLM` judge to score releases, measure how closely its verdicts agree with a human-labeled golden set, and run pairwise A/B comparisons in both presentation orders so each candidate appears first once and second once. This works because human calibration anchors your automated rubric to real domain expectations, while order swapping cancels out the tendency of many `LLM` judges to favor whichever candidate appears first. If you skip calibration or evaluate only a single `(A, B)` ordering, your release gate can silently promote a weaker prompt or model simply because the judge drifted from human standards or suffered from position bias.
4. **Gate releases with `pass^k` and stratified audits (`D4.1`, `D5.2`).** For production workflows governed by a Service-Level Agreement (`SLA`), require all `k` repeated trials to succeed using `pass^k`, and break out evaluation metrics by meaningful cohorts such as language, ticket category, or customer segment alongside `5–10%` stratified human audits. This works because `pass^k` measures whether a workflow succeeds reliably every single time, and cohort-level reporting exposes localized failures that get drowned out by a high global average. Relying on `pass@k` (which only requires at least one trial to pass) or tracking a single overall average invites two serious exam traps: shipping flaky workflows that only work intermittently, and missing Simpson's Paradox when a rare cohort collapses behind a rising overall score.

---

## 4. Scenario-Specific Code Delta: Pairwise Debiasing & `pass^k` Scoring (`D4.1`, `D5.2`)

For the full deterministic-check harness and `output_config.format` judge schema, see [D4 Study Guide](../Domain-Study-Guides/D4-Eval-Testing-and-Debugging.md). The scenario-specific delta below shows how to combine **pairwise A/B order swapping** (for model-upgrade comparisons) with **`pass^k` vs. `pass@k` aggregation**:

```python
from typing import Any, Callable


def judge_pairwise_unbiased(
    prompt: str,
    candidate_a: str,
    candidate_b: str,
    judge_fn: Callable[[str, str, str], str],
) -> str:
    """Compare (A, B) and (B, A) so position bias cannot decide a model upgrade."""
    first_pass = judge_fn(prompt, candidate_a, candidate_b)   # "FIRST", "SECOND", or "TIE"
    second_pass = judge_fn(prompt, candidate_b, candidate_a)  # Swapped presentation order
    if first_pass == "FIRST" and second_pass == "SECOND":
        return "A_WINS"
    if first_pass == "SECOND" and second_pass == "FIRST":
        return "B_WINS"
    return "TIE_OR_POSITION_BIASED"


def score_item_trials(trial_passed: list[bool]) -> dict[str, bool]:
    """Compute exploratory pass@k alongside production-SLA pass^k."""
    return {"pass_at_k": any(trial_passed), "pass_hat_k": all(trial_passed)}
```

**Step-by-step code walkthrough:**

- **`first_pass = judge_fn(prompt, candidate_a, candidate_b)` and `second_pass = judge_fn(prompt, candidate_b, candidate_a)`:** These two lines run the exact same pairwise evaluation twice with the candidate positions swapped. Swapping the order exposes position bias whenever a judge simply favors whichever response it reads first.
- **`if first_pass == "FIRST" and second_pass == "SECOND": return "A_WINS"`:** This check awards the win to candidate A only when the judge picks A as the first candidate in pass one and again as the second candidate in pass two. Requiring agreement across both passes prevents an inconsistent, order-driven win from skewing a model-upgrade decision.
- **`if first_pass == "SECOND" and second_pass == "FIRST": return "B_WINS"`:** This symmetric check awards the win to candidate B only when it beats candidate A in both presentation orders. Without both checks working together, the evaluator could silently bias results toward whichever model was passed into the second argument.
- **`return "TIE_OR_POSITION_BIASED"`:** Whenever the two passes disagree or report a tie, the function refuses to declare a winner instead of guessing. Treating conflicting verdicts as inconclusive stops noisy judge bias from triggering a false regression or an unjustified rollout.
- **`score_item_trials(trial_passed)` returning `any(trial_passed)` and `all(trial_passed)`:** Returning both metrics side by side separates exploratory capability (`pass_at_k`, where at least one trial succeeds) from production reliability (`pass_hat_k`, where every single trial succeeds). Keeping both values visible prevents teams from accidentally gating a strict production `SLA` on a forgiving best-of-`k` metric.

When triaging integration bugs (`D4.2`) such as blank `thinking` streams (`break` on `content_block_stop`), `HTTP 400` prefill rejections on `4.6+`/`5.x`, or fabricated values for non-nullable schema fields, see [D2 Study Guide](../Domain-Study-Guides/D2-Applications-and-Integration.md) and [D4 Study Guide](../Domain-Study-Guides/D4-Eval-Testing-and-Debugging.md).

---

## 5. Cross-Domain Synthesis Practice Questions

For single-domain scenarios on `pass^k` vs. `pass@k` and integration-vs-model triage, see `S12` and `S13` in [Scenarios.md](./Scenarios.md). Try these cross-domain synthesis questions before peeking:

### Q1. Detecting Cohort Regression During a Model Release Upgrade
When migrating from a pinned baseline to a newer Claude release (`D5.2`), overall golden-set accuracy rises from `91%` to `94%`, but Spanish-language billing tickets silently drop from `88%` to `40%`. Which practice catches this before launch?

- **A)** Track only the single global average accuracy across all 500 tickets.
- **B)** Run **stratified cohort reporting** across languages and categories in your golden-set gate and maintain 5–10% stratified human audits.
- **C)** Switch the evaluation metric from `pass^3` to `pass@3`.
- **D)** Remove Spanish tickets from the golden set to stabilize the average.

<details>
<summary>Show Answer & Explanation</summary>

- **Domain & Main Topic:** `D4.1` & `D5.2` (Stratified Audits & Model Release Planning)
- **Why Correct (`B`):** Stratifying evaluation results by language and category exposes localized drops that a single global average conceals. In this scenario, overall accuracy rose from `91%` to `94%`, yet Spanish-language billing tickets collapsed from `88%` to `40%`, which is a textbook example of Simpson's Paradox. Combining cohort-level reporting with ongoing `5–10%` stratified human audits ensures you catch silent regressions in smaller but business-critical segments before launch.
- **Why Other Options Are Incorrect:**
  - **A is wrong:** A global average can look tempting because it gives executives one simple number to track during a release review. However, high-volume English tickets can easily push the overall score up from `91%` to `94%` while completely masking a catastrophic failure in a smaller language cohort.
  - **C is wrong:** Switching from `pass^3` to `pass@3` sounds like it might make the evaluation more tolerant of variation, but it moves in the wrong direction for both reliability and observability. `pass@3` only requires one out of three trials to succeed, which weakens your production consistency bar and still hides which specific cohort is failing.
  - **D is wrong:** Removing failing Spanish tickets from the golden set might look like a quick way to make the metrics appear stable before a deadline. In reality, it blinds your release gate to a live production defect and guarantees that Spanish-speaking customers experience broken billing support after rollout.
- **When to Pick Which (Exam Hint):** Pick **stratified cohort reporting and stratified human audits** whenever a question describes a rising overall average paired with a severe drop in a smaller language, region, or category. Avoid options that aggregate everything into one headline score, relax the pass threshold with `pass@k`, or trim failing examples out of the golden set.

</details>

---

### Q2. Pairwise Model Upgrade Eval With Non-Nullable Schema Hallucinations
During a `D5.2` upgrade test from `claude-haiku-5-5` to `claude-sonnet-5-5`, a receipt extractor invents a fake `tax_id` whenever a receipt lacks one, and a pairwise judge always prefers whichever candidate is shown first. Which two fixes address both issues? (Select TWO)

- **A)** Make `tax_id` nullable (`["string", "null"]`) in `output_config.format` so the model can abstain instead of fabricating a value.
- **B)** Upgrade the extractor to `claude-opus-5-5` so it ignores the required non-null schema constraint.
- **C)** Run each pairwise comparison in both `(A, B)` and `(B, A)` order and discard inconsistent wins caused by position bias.
- **D)** Replace `output_config.format` with an assistant prefill `"{"`.
- **E)** Set `temperature=0.0` so the pairwise judge never exhibits position bias.

<details>
<summary>Show Answer & Explanation</summary>

- **Domain & Main Topic:** `D4.1`, `D4.2`, & `D5.2` (Schema Nullability Diagnosis & Pairwise Judge Debiasing)
- **Why Correct (`A`, `C`):** Allowing `null` on `tax_id` in `output_config.format` fixes a schema-design bug that otherwise forces Claude to invent a string whenever a receipt omits a tax identifier (`A`). Running every pairwise judge evaluation in both `(A, B)` and `(B, A)` order cancels out position bias by rejecting wins that flip when the two candidates swap slots (`C`). Together, these two changes fix the integration-layer fabrication defect and ensure the upgrade comparison between `claude-haiku-5-5` and `claude-sonnet-5-5` is trustworthy.
- **Why Other Options Are Incorrect:**
  - **B is wrong:** Upgrading to `claude-opus-5-5` can look tempting when you see hallucinations and assume the extractor needs a stronger model. However, strict `JSON` schema enforcement constrains every model tier identically, so even the largest model is forced to populate a non-nullable required field with a made-up value when the source receipt has none.
  - **D is wrong:** Teams migrating from older workflows sometimes reach for an assistant prefill like `"{"` to force valid `JSON` formatting. That fails outright here because assistant prefills return `HTTP 400` errors on `4.6+` and `5.x` models, and replacing `output_config.format` would also throw away structured schema enforcement.
  - **E is wrong:** Setting `temperature=0.0` seems like a natural way to make a judge deterministic and eliminate quirky bias. In practice, `temperature=0.0` returns an `HTTP 400` error on `4.7+` and `5.x` models, and deterministic decoding does not remove a model's structural preference for whichever candidate appears first in the prompt.
- **When to Pick Which (Exam Hint):** When a model fabricates values for missing fields under structured outputs, check **schema nullability** before blaming or upgrading the model tier. When an automated `LLM` judge consistently favors one slot, **swap the A/B presentation order** rather than adjusting temperature or switching to deprecated prefill hacks.

</details>

---

## 6. Self-Check & Exam-Day Memory Hook

- **Run deterministic Python checks before `LLM` judges (`D4.1`).** Always validate `JSON` syntax, math, required keys, and database citations in Python before calling a judge model. This prevents wasting tokens and introducing unnecessary variance on facts that code can check with exact certainty.
- **Calibrate `LLM` judges against human labels (`D4.1`).** Measure how well your automated judge agrees with a human-labeled golden set before using it to gate releases. Skipping calibration lets subtle rubric drift approve bad prompts or reject good ones without anyone noticing.
- **Swap candidate order in pairwise evaluations (`D4.1`).** Compare both `(A, B)` and `(B, A)` and discard inconsistent wins so position bias cannot pick the winner. Relying on a single presentation order can cause a judge to reward whichever model happens to appear first.
- **Require `pass^k` for production `SLA` workflows (`D4.1`).** Use `pass^k`, which requires every single trial to succeed, when grading customer-facing or automated production tasks. Using `pass@k` for a production gate risks shipping unreliable systems that only pass occasionally.
- **Fix integration defects before blaming the model (`D4.2`).** Always inspect `HTTP` status codes, `SSE` stream handling, `tool_result` pairing, and schema nullability before rewriting prompts or upgrading models. Blaming the model tier for a `400` error or a non-nullable schema field wastes budget without solving the root cause.
- **Use stratified cohort audits during model upgrades (`D5.2`).** Pair release gates with per-cohort metrics and `5–10%` stratified human audits across languages, categories, and rare edge cases. This prevents Simpson's Paradox, where a strong global average hides a severe regression in a smaller cohort.
