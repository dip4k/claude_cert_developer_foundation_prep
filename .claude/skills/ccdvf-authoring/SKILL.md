---
name: ccdvf-authoring
description: Workflow for authoring, updating, reviewing, and validating CCDV-F exam prep content (study guides, scenarios, questions, mock exams, cheat sheets, and Python 3.12+ labs). Use when editing or expanding any file in this repository.
---

# `CCDV-F` Authoring & Validation Workflow

Follow [AGENTS.md](../../../AGENTS.md) as the shared operating contract.

## 1. Pre-Flight Context Check
1. Read `SESSION-HANDOFF.md` and `Exam-Blueprint.md` to confirm the active blueprint (`v1.1`, effective Dec 7, 2026) and exact domain weights (`17/20/8/10/12/15/8/10`).
2. Check `Coverage-Matrix.md` to avoid duplicating an existing scenario, question, or diagnostic case.
3. Verify any API/SDK claims against `official-guides/` or current Anthropic documentation before writing.

## 2. Select the Right Template
- New question or mock item → `TEMPLATES/question-template.md`
- New scenario → `TEMPLATES/scenario-template.md`
- Study guide edit → `TEMPLATES/study-guide-template.md`
- New mock exam → `TEMPLATES/mock-exam-template.md`

## 3. Authoring Quality Gates
- **Full-sentence plain English:** Expand acronyms on first use; avoid telegraphic shorthand (`=`, `;`, `+`) outside code blocks.
- **Exact option-to-rationale match:** Verify every `A`/`B`/`C`/`D` (or `A`–`E` for `Select TWO`) rationale matches the printed option text and includes an Exam Hint.
- **Mermaid safety:** Include YAML frontmatter (`fontFamily: "Arial, sans-serif"`, `flowchart: { padding: 16 }`; omit top-level `htmlLabels`), wrap labels to `<= 25` chars/line, quote labels with punctuation, and omit hardcoded themes.
- **Python 3.12+ & stdlib `unittest`:** Keep runnable code compatible with `unittest` (no `pytest`-only features).
- **Portable links only:** Use repo-relative links for internal files and `https://` URLs for external docs.

## 4. Independent Review (For Substantial Changes)
Invoke read-only subagents in `.claude/agents/`:
- `technical-reviewer` for API/SDK accuracy, Mermaid syntax, and Q&A rationales
- `pedagogy-reviewer` for plain-language teaching and progressive disclosure
- `blueprint-auditor` for `v1.1` coverage, weights, counts, and link integrity

## 5. Sync & Validate
1. Update `README.md`, `docs/WIKI-HOME.md` (keep it free of local CLI commands, raw GitHub links, and repo maps), `Coverage-Matrix.md`, `SESSION-HANDOFF.md`, and `WORKLOG.md` if counts or structure changed, then rebuild `docs/wiki-data.js` (`python scripts/build_wiki_data.py`).
2. Run:
   ```powershell
   python -m unittest discover -s tests -t . -v
   python -m unittest discover -s Capstone -t Capstone -v
   python scripts/validate_repo.py
   ```
