# Domain Study Guide Template (`CCDV-F`)

Use this structure when authoring or updating a file in `Domain-Study-Guides/`.

---

# `DX` — `<Official Domain Name>` (`<Weight>%`)

**Blueprint Target:** ~`<N>` of 60 scored items (`v1.1`, Dec 7, 2026) · **Named Skills:** `<Skill 1>`, `<Skill 2>`, `<Skill 3>`

## 1. Why This Domain Matters
1–2 short paragraphs framing the real engineering problems tested in this domain, expanding every acronym on first use.

## 2. Core Mental Model & Diagram
Include a GitHub-safe Mermaid diagram (`htmlLabels: false` + `fontFamily: "Arial, sans-serif"` + `flowchart: { padding: 16 }`, labels `<= 25` chars/line).

## 3. Skill-by-Skill Walkthrough (`DX.1` – `DX.N`)
For each named skill:
- Explain the *why* and *how* in full, fluent sentences before introducing jargon.
- Show a minimal 5–15 line Python 3.12+ happy-path snippet or config directly beneath the concept.
- Include at least 1 worked numerical/token trace or before/after comparison table per guide.

## 4. Common Failure Modes & Exam Traps
Highlight look-alike pairs, incompatible API parameters, and misleading distractors—linking to [Cheat-Sheets/Exam-Distractors-and-Lookalikes.md](../Cheat-Sheets/Exam-Distractors-and-Lookalikes.md) instead of duplicating long tables.

## 5. Quick Practice Links
Link directly to matching scenarios in `Scenario-Bank/`, diagnostic cases in `Artifact-Diagnostics/`, and the domain notebook in `Notebooks/`.
