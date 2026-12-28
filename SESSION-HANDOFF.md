# SESSION-HANDOFF.md — Current Repo State

**Repository:** `claude_cert_developer_foundation_prep` (`CCDV-F` standalone exam prep)  
**Active Blueprint:** `v1.1` (Effective December 7, 2026)  
**Last Updated:** 2026-12-29

## Snapshot
- **Study Guides:** 8 guides (`Domain-Study-Guides/D1`–`D8`, 100% weight, each with Split-Pane Bug-Hunt code & Dense-Prose Option-Diff drills in Section 8.3)
- **Scenarios:** 25 scenarios (`Scenario-Bank/Scenarios.md`, `S01`–`S25`) + 11 cross-domain deep dives + [Question-Analysis-Framework.md](./Scenario-Bank/Question-Analysis-Framework.md) + [Progressive-Exercises.md](./Scenario-Bank/Progressive-Exercises.md)
- **Diagnostics:** 25 cases (`Artifact-Diagnostics/Diagnostics.md`, `AD01`–`AD25`)
- **Cheat Sheets & Revision:** [CCDV-F-One-Doc-Master-Notes.md](./Refreshers/CCDV-F-One-Doc-Master-Notes.md), [Comparison-Matrices.md](./Cheat-Sheets/Comparison-Matrices.md), [Technical-Glossary-and-Checklists.md](./Refreshers/Technical-Glossary-and-Checklists.md), and [Error-Notebook.md](./Error-Notebook.md)
- **Question Bank:** 47 items (`Question-Bank/Questions.md`, including `Q33`–`Q47` permissions/MCP/async/tool-design drill)
- **Mock Exams:** `Mock-Exam-11`–`14` (Dec 2026 exhibit-heavy parity) + `Mock-Exam-1`–`10` (earlier warmups) = 595 mock items (`642` total with Question Bank)
- **Python Labs:** `cert_diagnostics.py`, `Agent-Patterns/`, `Capstone/`, `Notebooks/` (`D1`–`D8` structured with **Part 1: Live API Execution** first and **Part 2: Offline Verification, `Try It Yourself` & Bug-Hunt Challenge Labs** at the end), `tests/`
- **Official Guides:** Archived PDFs in `official-guides/` (`v1.0` and `v1.1`)
- **Study Wiki & Exam Simulator:** `docs/` (`index.html`, `styles.css`, `app.js`, `README.md`) built from `.md`/`.ipynb` sources via `scripts/build_exam_data.py` and `scripts/build_wiki_data.py`, featuring `📘 Master Notes`, per-page `📝 My Notes`, simplified inline case-study exhibits, and always-accessible `🤖 Copy for AI` question analysis, plus `.github/workflows/pages.yml` for GitHub Pages.
- **Agentic Setup:** `AGENTS.md`, `GEMINI.md`, `CLAUDE.md`, `TEMPLATES/`, `.agents/skills/`, `.claude/skills/`, `.claude/agents/`, `scripts/validate_repo.py`

## Verified Invariants
- `python -m unittest discover -s tests -t . -v` → 33/33 passing
- `python -m unittest discover -s Capstone -t Capstone -v` → 7/7 passing
- `python scripts/validate_repo.py` → passing (`0` warnings, `AD01`–`AD25`, `642` total items across `Questions.md` and `Mock-Exam-1`–`14`, `50` Study Wiki pages in `docs/`)
- Python stack: 3.12+ with stdlib `unittest`

## Next-Session Starter Prompt
> Read `AGENTS.md`, `SESSION-HANDOFF.md`, and `WORKLOG.md`. Then run `python scripts/validate_repo.py` before starting the requested `CCDV-F` task.
