# 📚 Deep-Dive Scenario: Prompt Revision, Grounding & Full-Context vs. RAG (`CCDV-F v1.1`)

> 🔗 **Cross-Domain Synthesis:** This guide unifies scenarios `S18`, `S19`, and `S23` in [Scenarios.md](./Scenarios.md) across **Domain 2 (`D2.2`: Application Boundary)** and **Domain 6 (`D6.2`: Prompt Revision and `D6.4`: Grounding)**. It shows how to right-size cached full-context prompts versus Hybrid Retrieval-Augmented Generation (`RAG`), enforce `"not found"` abstention, and combine first-party (`1P`) `Files API` (Application Programming Interface) `Citations` with strict JavaScript Object Notation (`JSON`) output.

---

## 1. The Big Picture (In Plain English)

When teams build a document question-and-answer (`Q&A`) assistant, two costly mistakes dominate. The first mistake is **over-engineering** a vector database for a 12-page handbook that easily fits inside one cached prompt. The second mistake is **under-filtering** 50,000 rapidly changing documents without Access Control List (`ACL`) pre-filters. On the Claude Certified Developer – Foundations (`CCDV-F`) `v1.1` exam, questions in this area test whether you can **right-size your retrieval strategy**, enforce **grounded `"not found"` abstention**, and apply **evaluation-driven prompt revision**.

**Everyday Analogy — Keeping a Pocket Manual on Your Desk vs. Using a Library Card Catalog:**
If your team references one 12-page human resources (`HR`) handbook that changes once a quarter, you keep the entire booklet on your desk (`cached full-context`) so you never miss a footnote on page 11. If you work across 50,000 regional legal memos updated every 15 minutes with strict department clearance (`ACLs`), you use a searchable catalog (`Hybrid RAG` with pre-filter `ACLs`) so you only pull the authorized pages you need right now.

- **Domains Tested (`CCDV-F v1.1`):**
  - **Domain 2 (`20%`):** `D2.2` covers the application boundary, `system` versus `user` message placement, and `Files API` multi-format document ingestion.
  - **Domain 6 (`15%`):** `D6.2` covers prompt revision from evaluations using zero-shot and few-shot examples, and `D6.4` covers grounding, `"not found"` abstention, and choosing between full-context (`<= 80K` tokens) and Hybrid `RAG`.

---

## 2. Core Terminology & Study-Guide Anchor

Before diving into the synthesis flow, review the foundational corpus thresholds, `system` versus `user` placement rules, and `Files API` cloud-parity details in these anchor guides:
- [D2 Study Guide](../Domain-Study-Guides/D2-Applications-and-Integration.md) explains `system` versus `user` message roles, `cache_control`, and `Files API` availability across first-party (`1P`) Anthropic API versus Foundry, Bedrock, and Vertex.
- [D6 Study Guide](../Domain-Study-Guides/D6-Prompt-and-Context-Engineering.md) covers full-context (`<= 80K` tokens) versus Hybrid `RAG` (`> 100K` tokens), pre-filter `ACL`s, few-shot prompt revision, and the two-step `Citations` and `JSON` pipeline.
- [Quick-Reference.md](../Cheat-Sheets/Quick-Reference.md) and [Scenarios.md](./Scenarios.md) provide concise checklists and the underlying `S18`, `S19`, and `S23` scenarios.

---

## 3. How the System Works (Full-Context vs. Hybrid RAG Flow)

```mermaid
---
config:
  fontFamily: "Arial, sans-serif"
  flowchart:
    padding: 16
---
flowchart TD
    CORP{"Corpus Size &\nFreshness / ACLs?"} -->|"<= 80K Static, No ACLs"| G1["Cached Full-Context\n(<document> XML)"]
    CORP -->|"> 100K, Live, or ACLs"| G2["Hybrid RAG +\nPre-Filter ACLs"]
    G1 --> CITE["Cite Sections +\n'not found' Abstention"]
    G2 --> CITE
    CITE --> OUT{"Need Strict JSON\nSchema Too?"}
    OUT -->|"Yes"| O2["2-Step Pipeline:\nCite First -> Extract JSON"]
    OUT -->|"No"| O1["Direct Cited Answer"]
```

1. **Size and classify the corpus (`D6.4`):** Choose **cached full-context** when your corpus is `<= 80K` tokens, changes infrequently, and is shared by everyone without per-user permissions. Switch to **Hybrid `RAG` with pre-filter `ACL`s** when the corpus exceeds `100K` tokens, updates frequently, or requires user-specific access rules. Keeping a small, stable corpus in the prompt eliminates chunking errors and missed cross-references, while pre-filtering a large corpus guarantees that unauthorized chunks never enter the model context. Watch out for two classic exam traps: never fine-tune a model to memorize factual `Q&A` content, and never post-filter `ACL`s after generation because leaked facts may already be baked into the model's answer.
2. **Place rules in `system` and documents in `user` (`D2.2`):** Put your grounding instructions, citation requirements, and `"not found"` abstention rules in the `system` parameter, and place the escaped document text inside `<document id="...">` Extensible Markup Language (`XML`) tags within the `user` message behind `cache_control`. Separating instructions from reference data establishes a clear application boundary so untrusted document text is less likely to override your behavioral rules, while prompt caching avoids paying full input cost on every repeated question. If you forget to escape the document text, embedded tags can break out of `<document>` and confuse the prompt structure, and if you move volatile questions ahead of the cached block, you invalidate the cache prefix on every call.
3. **Separate `Citations` from strict `JSON` (`D6.4`):** When your application needs both span-level `citations={"enabled": True}` and schema-enforced `output_config.format`, run a **two-step pipeline** that generates the cited answer first and extracts strict `JSON` in a second call. These two features cannot be combined inside a single Messages API request, so splitting the workflow lets Claude verify exact source spans before formatting the final payload for downstream storage. A common exam trap is trying to force both flags into one API call or retrying the resulting error with backoff, which always fails because the combination is unsupported.
4. **Revise prompts from evaluation failures (`D6.2`):** Start with a clear zero-shot prompt, measure it against a golden evaluation set, and add **2–5 realistic few-shot examples** (including explicit `"not found"` abstentions) only when specific boundary cases drift. Realistic examples mirror the messy phrasing, amended clauses, and missing fields that actually appear in production, so the model learns the exact decision boundary instead of overfitting to clean textbook inputs. Avoid stuffing the `system` prompt with dozens of tidy synthetic examples or removing the `"not found"` escape hatch, because those choices bloat token costs and push the model toward confident hallucinations.

---

## 4. Scenario-Specific Code Delta: Cached Grounding & `Files API` Citations (`D2.2`, `D6.4`)

For full `RAG` pipelines and `output_config.format` schemas, see [D6 Study Guide](../Domain-Study-Guides/D6-Prompt-and-Context-Engineering.md). The scenario-specific delta below shows **XML-escaped cached `<document>` grounding** alongside **first-party (`1P`) `Files API` Portable Document Format (`PDF`) citations**. Note that `PDF` citations use `1`-indexed page numbers, while plain-text citations use `0`-indexed character offsets:

```python
import html


def ask_cached_handbook(client, doc_id: str, handbook_text: str, question: str) -> str:
    """Ground answers in an escaped, cached <document> block with 'not found' abstention."""
    safe_doc = f'<document id="{html.escape(doc_id, quote=True)}">\n{html.escape(handbook_text, quote=True)}\n</document>'
    resp = client.messages.create(
        model="claude-haiku-5-5", max_tokens=1024,
        system="Answer ONLY from <document>. Cite section headers. Reply 'not found' if absent.",
        messages=[{"role": "user", "content": [
            {"type": "text", "text": safe_doc, "cache_control": {"type": "ephemeral"}},
            {"type": "text", "text": f"Question: {question}"},
        ]}],
    )
    if resp.stop_reason != "end_turn":
        raise RuntimeError(f"Handbook answer incomplete: stop_reason={resp.stop_reason}")
    return "".join(b.text for b in resp.content if b.type == "text")


def query_pdf_citations_1p(client, pdf_bytes: bytes, question: str):
    """Upload once via 1P Files API (GA, rejected on Foundry), query Citations, and clean up."""
    uploaded = client.files.upload(file=("handbook.pdf", pdf_bytes, "application/pdf"))
    try:
        resp = client.messages.create(
            model="claude-haiku-5-5", max_tokens=1024,
            messages=[{"role": "user", "content": [
                {"type": "document", "source": {"type": "file", "file_id": uploaded.id}, "citations": {"enabled": True}},
                {"type": "text", "text": question},
            ]}],
        )
        if resp.stop_reason != "end_turn":
            raise RuntimeError(f"Cited query incomplete: stop_reason={resp.stop_reason}")
        return resp
    finally:
        client.files.delete(uploaded.id)  # Clean up temporary workspace files when done
```

### Step-by-Step Code Walkthrough

- **`html.escape(doc_id, quote=True)` and `html.escape(handbook_text, quote=True)`:** Escaping both the identifier attribute and the document body prevents raw characters or malicious `<document>` closing tags inside the handbook from breaking out of the XML wrapper. This prevents prompt-structure corruption and tag-spoofing bugs where untrusted text masquerades as instructions.
- **`system="Answer ONLY from <document>..."`:** Placing grounding and `"not found"` abstention rules in the `system` role separates authoritative instructions from user-supplied reference data. Leaving these rules inside the untrusted document text weakens the application boundary and increases hallucination when facts are absent.
- **`"cache_control": {"type": "ephemeral"}` on the static document block:** Marking the `<document>` block before the dynamic `Question:` block ensures the stable prefix stays cached across requests. If you accidentally put the changing question before the cached block, the prefix changes on every turn and you lose cache hits.
- **`if resp.stop_reason != "end_turn": raise RuntimeError(...)`:** Checking `stop_reason` in both helper functions guards against silently returning truncated or incomplete answers when output hits `max_tokens` or stops unexpectedly. Skipping this check lets half-finished answers or partial citations slip into production.
- **`client.files.upload(...)` with `{"type": "file", "file_id": uploaded.id}`:** Uploading the `PDF` once via the Generally Available (`GA`) first-party (`1P`) `Files API` avoids re-sending raw bytes on repeated queries and enables `citations={"enabled": True}` with `1`-indexed page references. Remember the cloud-parity trap: `file_id` is `1P`-only and is rejected on Azure Foundry, Amazon Bedrock, and Google Vertex AI, so multi-cloud apps must use inline base64 or cloud-native storage instead.
- **`finally: client.files.delete(uploaded.id)`:** Deleting temporary uploaded files in a `finally` block guarantees cleanup even if the Messages API call raises an exception. Without `finally`, failed queries leak orphaned files in the workspace.

---

## 5. Cross-Domain Synthesis Practice Questions

For core scenarios covering `<= 80K` full-context versus Hybrid `RAG` (`S19`), structured outputs combined with citations (`S18`), and `Files API` cloud parity (`S23`), see [Scenarios.md](./Scenarios.md). Try answering these cross-domain synthesis questions before expanding the explanations:

### Q1. Prompt Revision When Edge Cases Drift
An extraction prompt works well zero-shot on standard contracts, but fails on 4 recurring edge cases (such as amended addendums and missing dates) in your golden-set evaluation. What is the best `D6.2` and `D6.4` prompt revision?

- **A)** Add **2–5 realistic few-shot examples** demonstrating those exact edge cases and `"not found"` abstentions.
- **B)** Switch to `temperature=0.0` on `claude-sonnet-5-5`.
- **C)** Add 50 tidy synthetic examples to `system`.
- **D)** Remove `"not found"` so Claude always guesses a date.

<details>
<summary>Show Answer & Explanation</summary>

- **Domain & Main Topic:** `D6.2` and `D6.4` (Prompt Revision From Evaluation Failures and Abstention)
- **Why Correct (`A`):** Targeted, realistic few-shot examples directly show Claude how to handle the exact edge cases that failed in your golden evaluation set, including amended addendums and missing dates. Including explicit `"not found"` abstentions in those examples reinforces grounded behavior so the model knows when to refuse instead of guessing.
- **Why Other Options Are Incorrect:**
  - **B is wrong:** This option looks tempting because developers often try to make extraction more deterministic by lowering temperature. However, passing `temperature=0.0` returns a Hypertext Transfer Protocol (`HTTP`) `400` error on Claude `4.7+` and `5.x` models.
  - **C is wrong:** Adding a large batch of examples can sound thorough, but 50 tidy synthetic examples bloat input token cost and fail to teach the messy phrasing and structural quirks found in real contracts.
  - **D is wrong:** Removing `"not found"` can seem helpful if you want zero blank fields in your output, but forcing a guess whenever a date is missing directly increases hallucination and violates grounding rules.
- **When to Pick Which (Exam Hint):** Choose **2–5 realistic few-shot examples** drawn from actual failure cases (and include `"not found"` abstentions) whenever a zero-shot prompt starts drifting on boundary cases. Avoid temperature hacks or oversized synthetic example lists.

</details>

---

### Q2. Multi-Cloud `PDF` Grounding With Span Citations and Strict `JSON`
A compliance team migrating from the `1P` Anthropic API to Azure Foundry needs to query `PDF` handbooks, return span-level `Citations`, and store the final result as strict `JSON` via `output_config.format`. Passing `file_id` with both `citations={"enabled": True}` and `output_config.format` in one call fails. What fixes both issues?

- **A)** Replace `file_id` (`Files API`) with inline base64 `document` blocks (or Blob/object storage) for Foundry parity, and split into a **2-step pipeline** (cite first, then extract `JSON`).
- **B)** Keep `Files API` `file_id` and retry with exponential backoff on Foundry.
- **C)** Fine-tune `claude-sonnet-5-5` on the `PDF`s so neither `Citations` nor `output_config.format` is needed.
- **D)** Move the `PDF` bytes into `system` and keep `citations` + `output_config.format` in one call.

<details>
<summary>Show Answer & Explanation</summary>

- **Domain & Main Topic:** `D2.2` and `D6.4` (`Files API` Cloud Parity and the Two-Step `Citations` and `JSON` Pipeline)
- **Why Correct (`A`):** The `Files API` (`file_id`) is available only on the first-party (`1P`) Anthropic API and is rejected on Azure Foundry, Amazon Bedrock, and Google Vertex AI, so multi-cloud workloads must pass inline base64 `document` blocks or use cloud-native storage instead. In addition, `citations={"enabled": True}` cannot be combined with `output_config.format` in a single request, so you must split the workflow into a two-step pipeline that cites source spans first and extracts strict `JSON` in a second call.
- **Why Other Options Are Incorrect:**
  - **B is wrong:** Exponential backoff sounds standard for handling API errors, but it is only appropriate for transient failures like rate limits or temporary outages. An `HTTP 400` unsupported-feature error on Foundry will fail identically on every retry.
  - **C is wrong:** Fine-tuning looks appealing when you want to avoid runtime document wiring, but fine-tuning does not produce verifiable span-level citations or guarantee schema-enforced `JSON` output. It is also the wrong tool for factual `Q&A` over changing compliance handbooks.
  - **D is wrong:** Moving the `PDF` bytes into `system` is a tempting rearrangement, but it breaks the separation between rules and reference documents and does not resolve either the `citations` and `output_config.format` incompatibility or the lack of `Files API` support on Foundry.
- **When to Pick Which (Exam Hint):** Whenever a question mentions Foundry, Bedrock, or Vertex AI together with `file_id`, switch to **inline base64 or cloud-native storage** for parity. Whenever a question requires **both `Citations` and `output_config.format`**, always choose the **two-step cite-then-extract pipeline**.

</details>

---

## 6. Self-Check & Exam-Day Memory Hook

- **Keep small, static corpora in cached full-context (`D6.4`):** When your documents total `<= 80K` tokens, change rarely, and require no per-user permissions, wrap them in `<document>` tags with `cache_control` instead of over-engineering a vector database.
- **Use Hybrid `RAG` with pre-filter `ACL`s for large or sensitive corpora (`D6.4`):** Above `100K` tokens, under rapid updates, or when users have different clearances, filter permissions *before* retrieval so unauthorized chunks never enter Claude's context window or leak into the final answer.
- **Never fine-tune for factual `Q&A` (`D6.4`):** Fine-tuning adjusts style and behavior rather than providing grounded, auditable facts or span citations, and it goes stale as soon as a handbook changes.
- **Separate instructions from reference data (`D2.2`):** Keep grounding rules and the `"not found"` abstention directive inside `system`, and place XML-escaped documents inside `user` so untrusted text cannot hijack instructions and absent facts do not trigger hallucinations.
- **Split `Citations` and strict `JSON` into two calls (`D6.4`):** Because `citations={"enabled": True}` and `output_config.format` cannot share one Messages API request, generate the cited answer first and run a second extraction call to produce schema-enforced `JSON`.
- **Use cloud-portable document inputs (`D2.2`):** The `Files API` (`file_id`) is `1P`-only and is rejected on Foundry, Bedrock, and Vertex AI, so choose inline base64 or cloud-native object storage when your app must run across cloud providers.
- **Revise drifting prompts with realistic few-shot edge cases (`D6.2`):** When a zero-shot prompt misses recurring boundary cases in your evaluation set, add `2–5` realistic examples (including `"not found"` abstentions) rather than bloating the prompt with tidy synthetic examples or using invalid temperature overrides.
