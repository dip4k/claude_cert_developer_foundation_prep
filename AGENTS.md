# AGENTS.md — Shared Agent Operating Contract (`CCDV-F` Exam Prep)

This repository is the standalone **Claude Certified Developer – Foundations (`CCDV-F`)** exam preparation suite (**Blueprint `v1.1`**, effective **December 7, 2026**).

## Authoritative Files (Read in Order)
1. [README.md](./README.md) — Suite overview, Quick Start, exam logistics, and repository layout.
2. [Exam-Blueprint.md](./Exam-Blueprint.md) — All 8 domains, exact weights (`17/20/8/10/12/15/8/10`), and all 24 named skills.
3. [V1.0-to-V1.1-Delta.md](./V1.0-to-V1.1-Delta.md) — Changes from `v1.0` to `v1.1` (Dec 7, 2026).
4. [Coverage-Matrix.md](./Coverage-Matrix.md) — Skill-by-skill mapping to study guides, scenarios, diagnostics, questions, and mocks.
5. [SESSION-HANDOFF.md](./SESSION-HANDOFF.md) & [WORKLOG.md](./WORKLOG.md) — Current repo state, verified invariants, and change log.

## Core Operating Rules
- **Verify before claiming.** Never invent Anthropic API behaviors, SDK flags, model IDs, exam weights, retake policies, or pricing. Ground exam claims in `official-guides/` and `Exam-Blueprint.md`, and flag version-sensitive items clearly.
- **Strict role boundaries:**
  - Reviewers and auditors operate **read-only** and report findings with severity, file path, line range, evidence, and suggested fix.
  - Writers edit **only** explicitly assigned files. Never assign two writers to the same file concurrently.
  - Reviewers never rewrite their own review to `PASS`; fixes are applied by a writer and re-verified.
- **Plain-language teaching voice (Human-First Full-Sentence Rule):** Write in clear, complete sentences that explain *why* and *how* before introducing jargon or formulas. Expand technical acronyms on first use in a guide. Avoid telegraphic `=` / `;` / `+` shorthand outside code blocks and equations.
- **Progressive disclosure:** Start with a minimal happy-path Python 3.12+ example or concrete trace (10–15 lines) before introducing multi-class harnesses, edge cases, or large reference tables.
- **Python 3.12+ & stdlib `unittest` default:** All runnable code, diagnostics, agent patterns, capstone modules, and tests must work with Python 3.12+ and stdlib `unittest` (no `pytest`-only dependencies).
- **Q&A Option-to-Rationale & Exam-Hint Gate:** Every practice question and mock-exam item must follow [TEMPLATES/question-template.md](./TEMPLATES/question-template.md) and include:
  1. **Domain & Main Topic**
  2. **Why Correct**
  3. **Why Other Options Are Incorrect** (explicit per-letter rationale matching the exact printed options—never lumped shortcuts)
  4. **When to Pick Which (Exam Hint)**
  - Every `Select TWO` item uses **5 options (`A`–`E`)**.
- **Mermaid Diagram Standard (GitHub 12.3.0+ safe):**
  - Include YAML frontmatter with `fontFamily: "Arial, sans-serif"`, and `flowchart: { padding: 16 }` for flowcharts (omit top-level `htmlLabels`, which is invalid at top-level `config:` and removed in Mermaid 13.0.0).
  - Prefer `flowchart TD` for 4+ nodes (reserve `flowchart LR` for compact 2–3 node flows).
  - Wrap labels to `<= 25` chars per line (`<= 38` in `sequenceDiagram`) using `\n` in `flowchart`/`stateDiagram-v2` and `<br/>` in `sequenceDiagram`.
  - Quote labels containing spaces, parentheses, brackets, or punctuation. Avoid arbitrary HTML tags and hardcoded `theme` values.
- **Portable links only:** Use repo-relative links for internal files and `https://` URLs for external docs. Never embed machine-specific absolute paths (`C:\...`, `/Users/...`).
- **Keep counts and maps in sync:** Whenever adding/removing questions, mocks, scenarios, or diagnostics, update `README.md`, `docs/WIKI-HOME.md` (if counts/links change), `Coverage-Matrix.md`, `WORKLOG.md`, and `SESSION-HANDOFF.md` in the same change.
- **Study Wiki Homepage Isolation (`docs/WIKI-HOME.md`):** `scripts/build_wiki_data.py` uses `docs/WIKI-HOME.md` as the Study Wiki homepage (`README.md` key) so GitHub `README.md` edits never overwrite the Wiki homepage. Keep `docs/WIKI-HOME.md` free of local CLI commands (`unittest`, `validate_repo.py`, `http.server`), raw GitHub links, and repo directory maps.

## Standard Verification Commands
```powershell
python -m unittest discover -s tests -t . -v
python -m unittest discover -s Capstone -t Capstone -v
python scripts/validate_repo.py
```

## Platform Differences: Antigravity (Gemini) vs. Claude Code

| Capability | Antigravity / Gemini | Claude Code |
|---|---|---|
| Entry point | `GEMINI.md` + `AGENTS.md` | `CLAUDE.md` + `AGENTS.md` |
| Skills | `.agents/skills/<name>/SKILL.md` | `.claude/skills/<name>/SKILL.md` |
| Custom subagents | Dynamic via `define_subagent` / `invoke_subagent`, or built-in `research` | Static `.claude/agents/<name>.md` |
| Tool names | `read_file`, `write_file`, `edit_file`, `run_command`, `search_web` | `Read`, `Write`, `Edit`, `Grep`, `Glob`, `Bash`, `WebSearch`, `WebFetch` |
