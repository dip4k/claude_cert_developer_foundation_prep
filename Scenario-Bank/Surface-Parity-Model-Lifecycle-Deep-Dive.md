# 🌐 Deep-Dive Scenario: Surface Boundaries, Cloud Parity & Model Lifecycle (`CCDV-F v1.1`)

> 🔗 **Cross-Domain Synthesis:** Unifies `S07` (`D2.2`, `D2.4`) and `S08` (`D2.3`, `D5.2`) in [`Scenarios.md`](./Scenarios.md)—covering **how instructions behave across surfaces**, **what features break on Amazon Bedrock / Google Vertex AI / Microsoft Foundry**, and **how to pin and migrate models safely before retirement** with Python 3.12+ examples.

---

## 1. The Big Picture (In Plain English)

Code that passes on the **first-party (`1P`) Anthropic API** can fail instantly in other environments:
- **☁️ Cloud parity (`D2.4`):** Calling unsupported `1P` beta features on **Microsoft Foundry** triggers Hypertext Transfer Protocol (`HTTP`) `400`.
- **🧱 Surface boundary (`D2.2`):** Prompts copied from `claude.ai` or Claude Code behave differently in a stateless Messages API backend.
- **📌 Model lifecycle (`D2.3`, `D5.2`):** Floating model aliases can shift output formatting overnight in regulated Software Development Lifecycle (`SDLC`) pipelines.

**Everyday Analogy — Regional Power Outlets & Building Codes:**
Your laptop works right out of the box in your home office (`1P Anthropic API`), but plugging the exact same adapter into an enterprise hospital outlet (`Microsoft Foundry` or `Vertex AI`) without checking voltage and local building codes (`cloud feature parity` and Virtual Private Cloud (`VPC`) residency) trips the breaker (`HTTP 400`).

- **Domains Tested (`CCDV-F v1.1`):**
  - **Domain 2 (`20%`):** `D2.2` (Application boundary & surface behavior), `D2.3` (Model pinning, prompt versioning, `SDLC`), `D2.4` (Cloud parity & `400` feature rejections)
  - **Domain 5 (`12%`):** `D5.2` (Planning for model releases & retirements with regression evals)

### Top 3 `CCDV-F v1.1` Mistakes to Watch Out For
1. **Using `1P`-only features on Microsoft Foundry:** The Generally Available (`GA`) Files API (`client.files.*`, which replaces the legacy `beta.files` endpoint and `files-api-2025-04-14` header), Agent Skills, dynamic filtering, and programmatic tool calling all return **`HTTP 400`** on Microsoft Foundry. In addition, Managed Agents is unavailable on both Microsoft Foundry and Google Vertex AI.
2. **Using floating model aliases in regulated or Continuous Integration (`CI`) pipelines:** Always pin an **exact dated model ID** in production and `CI` so silent upstream updates cannot break downstream parsers or audit trails.
3. **Treating `claude.ai` / Claude Code conveniences as Messages API defaults:** In the raw Messages API, **your backend owns** session history, `system` prompts, tool execution, and Personally Identifiable Information (`PII`) boundaries.

---

## 2. Core Terminology & Study-Guide Anchor

- **Authoritative References:** Read the [D2 Applications & Integration Study Guide](../Domain-Study-Guides/D2-Applications-and-Integration.md) for the full cloud-provider parity matrix, `1P` beta headers, and `SDLC` pinning controls. Read the [D5 Model Selection Study Guide](../Domain-Study-Guides/D5-Model-Selection-and-Optimization.md) for model retirement planning (`D5.2`). Use [Quick-Reference.md](../Cheat-Sheets/Quick-Reference.md) for a quick list of deprecated parameters (`temperature=0.0`, `budget_tokens`, and assistant prefill).
- **Related Scenarios:** See `S07` and `S08` in [`Scenarios.md`](./Scenarios.md) for focused single-domain drills.

---

## 3. How the System Works (Surface & Cloud Parity Map)

```mermaid
---
config:
  fontFamily: "Arial, sans-serif"
  flowchart:
    padding: 16
---
flowchart TD
    App["Production Claude App"] --> Surf{"Which Surface?"}
    Surf -->|"Claude Code / CLI"| CC["Reads CLAUDE.md,\n.claude/rules,\nsettings.json & tools"]
    Surf -->|"Raw Messages API"| API["Stateless: App owns\nhistory, tools & boundary"]
    API --> Cloud{"Target Cloud?"}
    Cloud -->|"1P Anthropic API"| P1["Full parity:\nManaged Agents, Files,\nSkills, Batches"]
    Cloud -->|"Vertex AI / Bedrock"| VB["No Managed Agents on\nVertex; Bedrock Preview"]
    Cloud -->|"Microsoft Foundry"| MF["No Managed Agents;\n400 on Files, Skills,\nPTC"]
```

1. **Enforce the surface boundary on your backend (`D2.2`):** When you call the raw Messages API instead of using `claude.ai` or the Claude Code Command-Line Interface (`CLI`), you must build the `system` prompt, manage conversation history, run tools, and apply `PII` redaction entirely on your backend server. This design works because the raw Messages API is stateless and executes whatever instructions arrive in each request, without loading `CLAUDE.md` or `.claude/rules` automatically. If you forward browser-supplied `system` instructions or assume the API enforces `claude.ai` guardrails for you, an untrusted user can overwrite your policy rules or leak sensitive data.
2. **Verify feature parity on your target cloud before coding (`D2.4`):** Before turning on the `GA` Files API (`client.files.*`), Agent Skills, dynamic filtering, programmatic tool calling, or Managed Agents, confirm that your target host (`1P` Anthropic API, Amazon Bedrock, Google Vertex AI, or Microsoft Foundry) actually supports that feature. Checking parity up front matters because each cloud host exposes a different subset of `1P` capabilities, even though all of them speak the same core Messages API shape. If you skip this check and deploy `1P`-only features to Microsoft Foundry, requests fail immediately with `HTTP 400`, and retrying those calls never succeeds because the request itself is rejected as unsupported.
3. **Pin exact model snapshots, version prompts, and gate every upgrade (`D2.3`, `D5.2`):** Store an exact dated model ID in configuration (for example, `CLAUDE_PINNED_MODEL`), keep your prompts in Git alongside application code, and run golden-set evaluations before switching to a newer snapshot. Pinning and version control work because they make every production output reproducible and tie prompt changes directly to audit logs and pull requests. If you rely on floating model aliases in regulated or `CI` pipelines, an upstream model update can silently alter formatting, refusal behavior, or latency overnight and break downstream parsers without warning.

---

## 4. Usage Flow 1: Cloud-Portable Inline Document Fallback (`D2.4`)

**Scenario Delta:** To port a `1P` document-analysis app (GA `client.files.*`; legacy `beta.files`) onto **Microsoft Foundry** without triggering `HTTP 400` (`invalid_request_error`), replace the Files API reference with an inline base64 `document` block and a pinned model ID.

```python
import base64
import os
from anthropic import Anthropic

PINNED_MODEL = os.environ.get("CLAUDE_PINNED_MODEL", "claude-haiku-5-5")


def call_portable_pdf(client: Anthropic, pdf_bytes: bytes, question: str) -> str:
    """Send inline base64 PDF without 1P-only betas so Foundry never returns 400."""
    encoded_pdf = base64.standard_b64encode(pdf_bytes).decode("ascii")
    response = client.messages.create(
        model=PINNED_MODEL,
        max_tokens=1024,
        messages=[{
            "role": "user",
            "content": [
                {"type": "document", "source": {"type": "base64", "media_type": "application/pdf", "data": encoded_pdf}},
                {"type": "text", "text": question},
            ],
        }],
    )
    # Filter by block.type because ThinkingBlock may precede TextBlock.
    return "".join(block.text for block in response.content if block.type == "text")
```

**Step-by-step code walkthrough:**
- **Environment-based model pinning (`PINNED_MODEL = os.environ.get(...)`):** Reads the exact model snapshot from configuration instead of hardcoding a floating alias inside the request call. This prevents silent upstream model shifts across environments and makes rollback a configuration change rather than a code rewrite.
- **Standard base64 encoding (`encoded_pdf = base64.standard_b64encode(...)`):** Converts raw PDF bytes into an ASCII string that travels directly inside the Messages API payload. This removes the dependency on the `1P`-only Files API (`client.files.*`) and avoids `HTTP 400` rejections on Microsoft Foundry.
- **Inline `document` content block (`{"type": "document", "source": {"type": "base64", ...}}`):** Sends the PDF inline alongside the user's text question in a single stateless request. This works across cloud hosts that support inline documents without requiring server-side file storage or beta headers.
- **Block-type filtering on the response (`if block.type == "text"`):** Iterates over `response.content` and keeps only text blocks when assembling the final string. This prevents a runtime bug where code assumes `response.content[0]` is always text, because a `ThinkingBlock` can appear before the `TextBlock` when thinking is enabled.

See the [D2 Study Guide](../Domain-Study-Guides/D2-Applications-and-Integration.md) for the complete cloud-provider feature matrix.

---

## 5. Usage Flow 2: Safe Model-Upgrade Migration Checklist (`D2.3`, `D5.2`)

**Scenario Delta:** When you migrate a regulated extraction service off a retiring snapshot and onto `claude-sonnet-5-5` (or onto `claude-haiku-5-5` for high-volume extraction under `100K` tokens), follow these three steps in order:

1. **Audit and remove deprecated parameters first:** Strip out `temperature=0.0`, `budget_tokens`, and assistant prefill messages such as `{"role": "assistant", "content": "{"}` before running your first test call. On `4.6+` and `5.x` models, all three of those legacy patterns trigger `HTTP 400` invalid-request errors instead of silently falling back.
2. **Adopt adaptive thinking with explicit effort tuning:** Switch to `thinking={"type": "adaptive"}` paired with `output_config={"effort": ...}`. Then choose the `effort` level (`"low"`, `"medium"`, `"high"`, or `"max"`) that matches each task's complexity so you balance reasoning quality against latency and token cost.
3. **Run the pinned golden-set evaluation before cutting over:** Test the candidate snapshot using `pass^k` consistency checks and stratified cohorts to compare schema validity, refusal rate, and tail latency against your current baseline. Only update `CLAUDE_PINNED_MODEL` in production after the evaluation confirms there are no unacceptable regressions.

---

## 6. Practice Questions (Try Before Peeking!)

### Q1. Porting a `1P` App With `client.files.*` and `temperature=0.0` to Microsoft Foundry
An older `1P` extraction service uses the `GA` Files API (`client.files.*`, replacing the legacy `beta.files`), `temperature=0.0`, and a floating model alias. When migrating to **Microsoft Foundry** on `claude-sonnet-5-5`, requests fail with `HTTP 400`. What combination of fixes restores compatibility and release governance?

- **A)** Increase `max_tokens` and retry the `HTTP 400` with exponential backoff.
- **B)** Drop `client.files.*` in favor of inline base64/text content, remove `temperature=0.0`, pin an explicit dated model ID in config, and gate the cutover on golden-set evals.
- **C)** Switch the Foundry endpoint to `Managed Agents` so the Files API is supported.
- **D)** Move the prompt into a root `CLAUDE.md` file so Foundry loads it automatically.

<details>
<summary>Show Answer & Explanation</summary>

- **Domain & Main Topic:** `D2.3`, `D2.4`, and `D5.2` (Cloud Parity, `SDLC` Pinning, and Model Migration)
- **Why Correct (`B`):** Microsoft Foundry rejects `1P`-only Files API requests with `HTTP 400`, so switching to inline base64 or text content removes the cloud-parity failure. Removing `temperature=0.0` resolves the second `HTTP 400` cause because `4.7+` and `5.x` models no longer accept that deprecated parameter. Pinning an explicit dated model ID in configuration and gating the cutover on golden-set evaluations restores `SDLC` governance so future model updates cannot cause silent regressions.
- **Why Other Options Are Incorrect:**
  - **A is wrong:** This option looks tempting if you treat every API failure as a transient error or output-length limit. However, `HTTP 400` signals an invalid request caused by unsupported features or parameters, so increasing `max_tokens` or retrying with exponential backoff will fail identically every time.
  - **C is wrong:** This option sounds plausible if you assume Managed Agents acts as a full-parity wrapper across all cloud hosts. In reality, Managed Agents is unavailable on Microsoft Foundry (and Google Vertex AI), so it cannot unlock the Files API there.
  - **D is wrong:** This option confuses Claude Code workspace conventions with hosted API behavior. Raw Messages API and Microsoft Foundry endpoints never read a repository `CLAUDE.md` file automatically, so moving the prompt there would simply omit your instructions.
- **When to Pick Which (Exam Hint):** Whenever an exam scenario reports `HTTP 400` after porting a `1P` app to Microsoft Foundry, inspect two places first. Check for `1P`-only features (`client.files.*`, Agent Skills, dynamic filtering, and programmatic tool calling) and check for deprecated `4.6+`/`5.x` parameters (`temperature=0.0`, `budget_tokens`, and assistant prefill). Pair the compatibility fix with an explicit pinned model ID and golden-set evaluation whenever the question also mentions release governance or migrations.

</details>

---

### Q2. Owning the Application Boundary on the Raw Messages API
A web app forwards a JavaScript Object Notation (`JSON`) payload from the browser—including `system` instructions and full conversation `messages`—directly to `client.messages.create()`. A security review flags this as a critical defect. Why?

- **A)** On the stateless Messages API, **your backend owns the application boundary**: trusting client-supplied `system` prompts lets users overwrite safety/policy rules and leak `PII`.
- **B)** The Messages API automatically loads `CLAUDE.md` to override the browser's `system` prompt.
- **C)** `messages` cannot contain more than 1 turn on the Messages API.
- **D)** Zero Data Retention (`ZDR`) automatically sanitizes browser-supplied `system` prompts.

<details>
<summary>Show Answer & Explanation</summary>

- **Domain & Main Topic:** `D2.2` (Application Boundary and Surface Behavior)
- **Why Correct (`A`):** Unlike `claude.ai` or Claude Code, the raw Messages API is completely stateless and executes whatever `system` prompt and `messages` array your server passes in. Because the API does not enforce client-versus-developer trust boundaries for you, forwarding browser-supplied `system` instructions lets any user replace your safety rules, hijack tool behavior, or expose `PII`. Your backend must construct `system` prompts, enforce authorization, and manage conversation state itself.
- **Why Other Options Are Incorrect:**
  - **B is wrong:** This distractor mixes up Claude Code with the raw Messages API. While Claude Code automatically loads project context from `CLAUDE.md`, the raw Messages API has no access to your repository and never overrides a request's `system` field.
  - **C is wrong:** This option sounds like a strict statelessness rule, but it misstates how the API works. Statelessness means the server does not remember past turns on its own, yet you can and should pass full multi-turn histories explicitly inside the `messages` array.
  - **D is wrong:** This option confuses privacy controls with input validation. Zero Data Retention (`ZDR`) limits whether Anthropic retains request and response payloads on disk, and it never inspects, sanitizes, or rejects untrusted `system` prompts sent by a browser.
- **When to Pick Which (Exam Hint):** Pick the option that keeps trust boundaries on your backend whenever a question asks about raw Messages API security or surface differences. On the Messages API, your server must always construct `system` prompts, verify tool permissions, store conversation history, and scrub `PII` before calling `client.messages.create()`.

</details>

---

## 7. Self-Check & Exam-Day Memory Hook

- **Own the stateless Messages API boundary on your backend (`D2.2`).** Always construct `system` prompts, store conversation history, enforce tool permissions, and redact `PII` on your server so untrusted client payloads cannot override your policy rules or leak sensitive data.
- **Do not expect `CLAUDE.md` or `claude.ai` defaults on API endpoints (`D2.2`).** Raw Messages API and cloud-hosted endpoints ignore repository instruction files, so any required guidance must be sent explicitly in each request.
- **Strip `1P`-only features before deploying to Microsoft Foundry (`D2.4`).** Replace `client.files.*`, Agent Skills, dynamic filtering, programmatic tool calling, and Managed Agents assumptions with portable alternatives such as inline base64 documents to avoid `HTTP 400` rejections.
- **Remove deprecated parameters before migrating to `4.6+` or `5.x` models (`D5.2`).** Delete `temperature=0.0`, `budget_tokens`, and assistant prefill messages, and switch to adaptive thinking with explicit `effort` levels so requests do not fail with `HTTP 400`.
- **Pin exact dated model IDs and gate upgrades with golden-set evaluations (`D2.3`, `D5.2`).** Keep prompts in Git and compare schema validity, refusal rate, and tail latency on a pinned baseline so floating aliases never break downstream parsers silently.
