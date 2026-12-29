# 🎬 Deep-Dive Scenario: Structured Data Extraction (`CCDV-F v1.1`)

> 🔗 **Cross-Domain Synthesis:** Unifies `S01` (`D1.1`), `S06` (`D2.1`), `S14` (`D5.1`), and `S18` (`D6.2`–`D6.3`) in [`Scenarios.md`](./Scenarios.md) into one end-to-end extraction playbook.

---

## 1. The Big Picture (In Plain English)

Imagine an accounts-payable or medical-intake pipeline that reads messy Portable Document Format (PDF) files, receipts, and forms into PostgreSQL and JavaScript Object Notation (JSON) records, checks the arithmetic, and escalates uncertain cases to a human reviewer. Three core goals define the engineering contract for this system:
- **📐 Guaranteed JSON shape:** Every successful run produces output that strictly matches your target schema.
- **🚫 Zero fabricated facts:** Whenever a value is missing from the source document, that field stays `null` instead of being guessed by the model.
- **✅ Modern Software Development Kit (SDK) safety:** Requests follow current Claude `4.6+` and `5.x` rules so they never trigger unexpected `400` errors.

**Everyday Analogy — A Customs Declaration with an "N/A" Box:**
If a customs form has a mandatory box asking for *"Serial Number of Secondary Electronics"* and offers no `"N/A"` or `"None"` option, travelers who do not carry a second device are pressured to write something anyway. In structured JSON extraction, marking an optional field (such as `tax_id` or `purchase_order_number`) as a required non-null `"string"` forces Claude to invent a realistic fake value whenever the document omits it.

- **Domains Tested (`CCDV-F v1.1`):**
  - **Domain 1 (`17%`):** `D1.1` covers choosing a deterministic workflow instead of an autonomous Reasoning and Acting (ReAct) loop.
  - **Domain 2 (`20%`):** `D2.1` covers structured outputs via `output_config.format`, Realtime versus Message Batches Application Programming Interface (API) selection, and the Zero Data Retention (`ZDR`) exclusion for batches.
  - **Domain 4 (`10%`):** `D4.2` covers isolating failure modes and choosing between bounded closed-loop retries and failing fast.
  - **Domain 5 (`12%`):** `D5.1` covers `thinking={"type": "adaptive"}` and removing `temperature` or assistant prefill on Claude `4.7+` and `5.x`, while `D5.2` covers the Haiku `5.5` `>100K` token `5x` price cliff.
  - **Domain 6 (`15%`):** `D6.3` covers strict schema validation, defensive fallback parsing, and the incompatibility between `output_config.format` and `citations`.

### Top 3 `CCDV-F v1.1` Mistakes to Watch Out For
1. **Assuming valid JSON means true facts:** `output_config={"format": ...}` enforces **syntax and types**, not arithmetic or truth. You still need deterministic Python checks (`abs(subtotal + tax - total) < 0.02`) before writing to a database.
2. **Using `4.5`-era habits on `4.6+` / `5.x`:** Passing assistant prefill `"{"` (`4.6+`), `budget_tokens` (`4.7+`/`5.x`), `temperature=0.0` (`4.7+`/`5.x`), or combining `output_config.format` with `citations={"enabled": True}` in one call all return **`400 BadRequestError`**.
3. **Retrying when a fact is absent from the source document:** If a receipt has no `tax_id`, retrying cannot conjure ink onto the page—it only pressures the model to hallucinate.

---

## 2. Core Terminology & Study-Guide Anchor

For complete schema syntax, batch limits, and model-tier tables, see [D1 Study Guide](../Domain-Study-Guides/D1-Agents-and-Workflows.md), [D2 Study Guide](../Domain-Study-Guides/D2-Applications-and-Integration.md), [D5 Study Guide](../Domain-Study-Guides/D5-Model-Selection-and-Optimization.md), and [D6 Study Guide](../Domain-Study-Guides/D6-Prompt-and-Context-Engineering.md). Key terms in this scenario:
- **`output_config.format`:** This API parameter constrains token generation to a JSON Schema (or a Pydantic model through `.parse()`), which guarantees valid syntax and types without guaranteeing factual accuracy or correct math.
- **Zero Data Retention (`ZDR`):** This is a contractual data-retention policy that forbids storing customer prompts and responses. Message Batches results are stored for `29` days and are therefore **excluded** from `ZDR`.
- **Haiku `5.5` `>100K` price cliff:** Requests that exceed `100,000` input tokens on `claude-haiku-5-5` trigger a `5x` price jump, which makes `claude-sonnet-5-5` the safer and more predictable choice for large multi-page dossiers.

---

## 3. How the System Works (End-to-End Extraction Flow)

```mermaid
---
config:
  fontFamily: "Arial, sans-serif"
  flowchart:
    padding: 16
---
flowchart TD
    Doc["Messy Document"] --> Lane{"SLA >= 1h &\nNo ZDR?"}
    Lane -->|Yes| Batch["Batch API (50% off)"]
    Lane -->|No| RT["Realtime Messages API"]
    Batch --> Mode["1-Step Schema OR\n2-Step Cite -> JSON"]
    RT --> Mode
    Mode --> Check["Defensive Parse +\nPython Math Check"]
    Check -->|Pass| Save["Auto-Save / Spot Audit"]
    Check -->|Fail| Retry["Bounded Retry or\nHuman Queue"]
```

### Four-Stage Extraction Flow
1. **Pick the API lane and model tier (`D2.1`, `D5.2`):** Keep control flow inside a deterministic Python **workflow** that runs extraction, arithmetic validation, and database insertion in fixed order, rather than handing control to an autonomous ReAct loop. Route live workloads that require under `2` seconds of latency or strict `ZDR` compliance to the **Realtime** Messages API, and route non-`ZDR` backlogs that can tolerate up to a `24`-hour Service Level Agreement (SLA) to the **Message Batches** API for a `50%` discount (keeping each batch at or below `100,000` requests and `256` megabytes). Choose `claude-haiku-5-5` for documents at or below `100,000` tokens, and switch to `claude-sonnet-5-5` above `100,000` tokens so you avoid Haiku's `5x` price cliff. If you accidentally send a `ZDR` workload to Message Batches or exceed `100,000` requests in one batch, you violate compliance or hit an API ceiling; if you put a fixed extraction pipeline inside a ReAct loop, you pay extra tokens for unpredictable retries.
2. **Build a `400`-safe schema and citations pipeline (`D5.1`, `D6.3`):** Declare any field that might be missing on a source document as `["string", "null"]`, and include `"other"` or `"unclear"` escape hatches inside enum definitions so the model is never trapped into guessing. Pass raw JSON Schemas through **`anthropic.transform_schema()`** before calling the API so unsupported validation keywords such as `minimum` or `minLength` are stripped cleanly instead of triggering an **Hypertext Transfer Protocol (HTTP) `400`** error, then enforce those business bounds in Python after parsing. Never combine assistant prefill, `budget_tokens`, `temperature`, `top_p`, `top_k`, or `citations={"enabled": True}` with `output_config.format` on Claude `4.6+` or `5.x`. If you need both source citations and strict JSON output, split the work into a **two-step pipeline** that extracts citations first and converts the result into structured JSON in a second call; trying to combine them in one request triggers an immediate `400 BadRequestError` on the exam.
   ```python
   import anthropic

   safe_schema = anthropic.transform_schema(EXTRACTION_SCHEMA)
   response = client.messages.create(
       model="claude-haiku-5-5",
       max_tokens=1024,
       output_config={"effort": "low", "format": {"type": "json_schema", "schema": safe_schema}},
       messages=[{"role": "user", "content": doc_text}],
   )
   if response.stop_reason != "end_turn":  # Guards max_tokens, refusal, and 5.6 schema_enforcement_failed (HTTP 200 billed)
       raise RuntimeError(f"Cannot parse structured output: stop_reason={response.stop_reason}")
   raw_text = "".join(b.text for b in response.content if b.type == "text")  # Never index content[0].text
   ```
   **Step-by-step code walkthrough:**
   - `safe_schema = anthropic.transform_schema(EXTRACTION_SCHEMA)` removes or adapts JSON Schema keywords that the API does not accept natively, which prevents `HTTP 400` validation failures caused by constraints like `minimum` or `minLength`.
   - `output_config={"effort": "low", "format": {"type": "json_schema", "schema": safe_schema}}` asks the model to apply low reasoning effort and enforces the transformed JSON Schema during token generation, avoiding legacy habits such as assistant prefill or `temperature=0.0` that fail on Claude `4.7+` and `5.x`.
   - `if response.stop_reason != "end_turn":` checks that generation actually finished normally before you attempt to parse JSON. This single guard catches truncated outputs (`max_tokens`), safety refusals, and Claude `5.6` **`schema_enforcement_failed`** responses, which still return `HTTP 200` and bill generated tokens even though the JSON is unusable.
   - `raw_text = "".join(b.text for b in response.content if b.type == "text")` collects only text blocks instead of blindly reading `content[0].text`. This prevents runtime `AttributeError` crashes whenever a non-text block (such as a thinking block) appears before the text block in `response.content`.
3. **Validate deterministically and isolate retries (`D4.2`, `D6.3`):** After confirming `stop_reason == "end_turn"` and filtering for `block.type == "text"`, strip any fallback markdown code fences before parsing and run a deterministic Python arithmetic check (`abs(subtotal + tax_amount - total_amount) < 0.02`). If the math fails, the mistake is usually fixable by showing the model what went wrong, so send a **three-part closed-loop retry** containing the original document, the invalid JSON, and the exact arithmetic difference. By contrast, when a field like `tax_id` comes back `null` because the receipt truly omitted it, accept `null` immediately and do not retry. Treating missing source facts as retryable errors wastes money and pressures the model to hallucinate realistic-looking values on the next attempt.
4. **Route records and audit for silent drift (`D4.1`):** Automatically commit records whose confidence meets or exceeds `0.90` to the database, while routing lower-confidence or repeatedly failing records to a human review queue. At the same time, run a **10% stratified sample audit** across vendors and document types rather than relying only on schema pass rates. This catches silent vendor template drift where the JSON remains syntactically valid and passes every type check, yet fields start shifting into the wrong columns.

### Worked Trace: Backlog Scale, `ZDR` & Price-Cliff Routing

| Scenario Variant | Binding Constraint | Selected Lane & Model | Outcome |
|---|---|---|---|
| **50K archived PDFs (`45K` tok, no `ZDR`)** | `12h` SLA, no `ZDR` | `message_batches` + `haiku-5-5` + `cache_control` | `50%` Batch discount stacked with cache reads |
| **120K archived PDFs (`45K` tok, no `ZDR`)** | Exceeds `100K`/batch | 2 batches (`60K` each) on `haiku-5-5` | Respects `100K` requests / `256 MB` ceiling |
| **50K medical intakes (`ZDR` required)** | Strict `0`-day `ZDR` | `realtime_messages` + `haiku-5-5` | Batch API disqualified (29-day retention) |
| **130K-token multi-page dossier** | `>100K` tokens | `claude-sonnet-5-5` | Avoids `haiku-5-5`'s `5x` price cliff above `100K` |

---

## 4. Cross-Domain Practice Questions

> 💡 For `S01` (workflow vs. agent), `S06` (batch vs. `ZDR`), `S14` (`4.6+`/`5.x` `400` traps), and `S18` (citations + `output_config`), practice in [`Scenarios.md`](./Scenarios.md). Below are two targeted synthesis questions.

### Q1. Stopping Fabricated Tax IDs Without Dropping Schema Enforcement
An accounts payable pipeline uses `output_config={"format": ...}` to extract vendor receipts. Cash receipts frequently omit a vendor Tax ID, yet the model keeps inventing strings like `"TAX-001928"`. In the schema, `tax_id` is declared as `{"type": "string"}` in `required`. What fixes the root cause?

- **A)** Keep `"type": "string"` and add *"NEVER invent a Tax ID"* in uppercase to the `system` prompt.
- **B)** Change `tax_id` to `{"type": ["string", "null"]}` (or nullable) and instruct the model to return `null` when absent.
- **C)** Add a `max_turns=5` autonomous `ClaudeSDKClient` loop so the model retries whenever `tax_id` looks fake.
- **D)** Set `temperature=0.0` on `claude-haiku-5-5` so the model stops guessing.

<details>
<summary>Show Answer & Explanation</summary>

- **Domain & Main Topic:** `D6.3` (Structured Output and Defensive Parsing)
- **Why Correct (`B`):** Strict JSON schema constraints are enforced directly during token generation rather than checked afterward. When `tax_id` only allows `"string"`, the output grammar makes `null` impossible, which forces the model to invent characters even when no Tax ID appears on the receipt. Declaring the field as `["string", "null"]` and instructing the model to emit `null` when absent removes that structural trap while preserving full schema enforcement.
- **Why Other Options Are Incorrect:**
  - **A is wrong:** This option looks tempting because stronger system prompt wording often improves ordinary text generation. However, probabilistic prompt instructions can never override a hard JSON grammar constraint that forbids `null`, so the model is still forced to emit a string.
  - **C is wrong:** Retrying looks helpful when you want the model to double-check its work, but no amount of extra turns can conjure ink onto a receipt that omits a Tax ID. It also turns a simple deterministic extraction workflow into an expensive autonomous loop that still faces the same impossible schema rule.
  - **D is wrong:** Developers often reach for `temperature=0.0` to reduce hallucinations, but passing `temperature=0.0` returns an `HTTP 400` error on Claude `4.7+` and `5.x`. Even on older models, lowering temperature cannot override a schema constraint that forbids `null`.
- **When to Pick Which (Exam Hint):** Whenever a schema-constrained extractor invents values for missing fields, inspect and fix the **schema definition** first by allowing `["string", "null"]` or adding `"other"` and `"unclear"` enum values before rewriting prompts or adding retries.

</details>

---

### Q2. Nightly 120,000-Document Backlog Under Batch Limits & `ZDR`
A compliance team must extract structured JSON from 120,000 archived contracts (`~45,000` tokens each) overnight within a 12-hour window. Legal confirms **Zero Data Retention (`ZDR`) is NOT required** for this archive. What is the most cost-effective compliant architecture?

- **A)** Submit two batches of 60,000 requests each to the **Message Batches API** using `claude-haiku-5-5` with `cache_control` on the shared extraction instructions.
- **B)** Submit all 120,000 requests in a single Message Batches API call to minimize HTTP overhead.
- **C)** Run 200 concurrent workers against the Realtime Messages API because Batch API results are excluded from `ZDR`.
- **D)** Route all 120,000 contracts to `claude-opus-5-5` via Realtime API with `effort="max"`.

<details>
<summary>Show Answer & Explanation</summary>

- **Domain & Main Topic:** `D2.1` (Realtime vs. Batch Processing) and `D5.2` / `D5.3` (Model Tier and Cost Optimization)
- **Why Correct (`A`):** Because `ZDR` is explicitly not required and the 12-hour SLA fits comfortably inside the `24`-hour Message Batches window, using the Message Batches API unlocks a **50% discount** that stacks with prompt caching via `cache_control`. Splitting 120,000 contracts into two batches of `60,000` requests stays safely below the **`100,000`-request and `256` megabyte per-batch ceiling**. In addition, each contract is roughly `45,000` tokens, which stays well under `claude-haiku-5-5`'s `100,000`-token `5x` price cliff.
- **Why Other Options Are Incorrect:**
  - **B is wrong:** Submitting everything in one call sounds simpler to orchestrate, but 120,000 requests exceeds the hard `100,000`-request limit per Message Batch, so the submission will be rejected.
  - **C is wrong:** This distractor mixes a true API fact with a false scenario premise. Although Message Batches results are indeed excluded from `ZDR`, the scenario explicitly states that legal confirmed `ZDR` is **not** required, so running 200 concurrent Realtime workers wastes half of the token budget.
  - **D is wrong:** Reaching for the strongest model and maximum effort can look like a safe way to maximize quality, but `claude-opus-5-5` with `effort="max"` over the Realtime API is massively over-provisioned and far more expensive than necessary for routine structured extraction.
- **When to Pick Which (Exam Hint):** Check three gates in order before selecting Message Batches on the exam: confirm that the SLA can tolerate up to `24` hours, confirm that `ZDR` is **not** required, and confirm that every individual batch stays at or below `100,000` requests and `256` megabytes.

</details>

---

## 5. Self-Check & Exam-Day Memory Hook

- **Keep fixed extraction steps in a deterministic Python workflow.** Avoid handing a predictable pipeline to an autonomous ReAct loop, which adds unnecessary latency, cost, and retry risk.
- **Allow `null` in your JSON Schema for any field that might be missing.** Non-null string constraints force the model to invent realistic fake values instead of admitting a fact is absent from the document.
- **Validate arithmetic and business bounds in Python after parsing.** Schema enforcement only guarantees valid JSON syntax and types, so deterministic checks such as `abs(subtotal + tax - total) < 0.02` remain essential before writing to a database.
- **Sanitize schemas with `anthropic.transform_schema()` before calling the API.** Leaving unsupported keywords such as `minimum` or `minLength` in a raw schema triggers `HTTP 400` errors on strict structured-output requests.
- **Check `stop_reason == "end_turn"` and filter for `block.type == "text"` on every response.** This prevents parsing truncated outputs, refusals, or Claude `5.6` `schema_enforcement_failed` responses (which return `HTTP 200` and are still billed), and avoids crashing when non-text blocks appear before text.
- **Drop `4.5`-era parameters and separate Citations from JSON on Claude `4.6+` and `5.x`.** Passing assistant prefill, `budget_tokens`, `temperature`, `top_p`, `top_k`, or combining `citations={"enabled": True}` with `output_config.format` in a single request returns `400 BadRequestError`, so run Citations and JSON extraction as two separate calls.
- **Match the API lane and model tier to `ZDR`, batch limits, and the `100K` price cliff.** Use Message Batches for non-`ZDR` workloads with a `24`-hour tolerance (keeping each batch at or below `100,000` requests and `256` megabytes), and route documents above `100,000` tokens to `claude-sonnet-5-5` instead of `claude-haiku-5-5`.

**Exam-Day Memory Hook:** *"Use a Python workflow for fixed steps, make missing-prone schema fields nullable, verify arithmetic deterministically in Python, split Citations and JSON into two steps without legacy `4.5` parameters on `5.x`, and route non-`ZDR` backlogs to Message Batches while keeping documents over `100,000` tokens off Haiku `5.5`."*
