# SESSION-HANDOFF.md — Current Repo State

**Repository:** `claude_cert_developer_foundation_prep` (`CCDV-F` standalone exam prep)  
**Active Blueprint:** `v1.1` (Effective December 7, 2026)  
**Last Updated:** 2026-12-24

## Snapshot
- **Study Guides:** 8 guides (`Domain-Study-Guides/D1`–`D8`, 100% weight)
- **Scenarios:** 24 scenarios (`Scenario-Bank/Scenarios.md`) + 11 cross-domain deep dives
- **Diagnostics:** 16 cases (`Artifact-Diagnostics/Diagnostics.md`)
- **Question Bank:** 32 items (`Question-Bank/Questions.md`)
- **Mock Exams:** 8x 35-item sprints (`Mock-Exam-1`–`6`, `Mock-Exam-9-Troubleshooting-Hard`, `Mock-Exam-10-Shared-Scenarios-Hard`) + 2x 70-item full-length sims (`Mock-Exam-7-Full-Length`, `Mock-Exam-8-Full-Length-Hard`) = 420 mock items (`452` total with Question Bank)
- **Python Labs:** `cert_diagnostics.py`, `Agent-Patterns/`, `Capstone/`, `Notebooks/` (`D1`–`D8`), `tests/`
- **Official Guides:** Archived PDFs in `official-guides/` (`v1.0` and `v1.1`)
- **Study Wiki & Exam Simulator:** `docs/` (`index.html`, `styles.css`, `app.js`, `README.md`) built from `.md`/`.ipynb` sources via `scripts/build_exam_data.py` and `scripts/build_wiki_data.py`, plus `.github/workflows/pages.yml` for GitHub Pages.
- **Agentic Setup:** `AGENTS.md`, `GEMINI.md`, `CLAUDE.md`, `TEMPLATES/`, `.agents/skills/`, `.claude/skills/`, `.claude/agents/`, `scripts/validate_repo.py`

## Verified Invariants
- `python -m unittest discover -s tests -t . -v` → 32/32 passing
- `python -m unittest discover -s Capstone -t Capstone -v` → 7/7 passing
- Python stack: 3.12+ with stdlib `unittest`

## Next-Session Starter Prompt
> Read `AGENTS.md`, `SESSION-HANDOFF.md`, and `WORKLOG.md`. Then run `python scripts/validate_repo.py` before starting the requested `CCDV-F` task.
