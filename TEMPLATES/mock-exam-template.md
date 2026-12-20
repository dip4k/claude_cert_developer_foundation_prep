# Mock Exam Template (`CCDV-F v1.1`)

Use this blueprint distribution when authoring a new mock exam under `Mock-Exams/`.

## Target Distributions

| Domain | Weight | 35-Item Sprint | Full 70-Item (60 Scored + 10 Unscored) |
|---|---:|---:|---:|
| **D1** Agents and Workflows | 17% | 6 | 10 scored + 2 pretest (`12`) |
| **D2** Applications and Integration | 20% | 7 | 12 scored + 2 pretest (`14`) |
| **D3** Claude Code | 8% | 3 | 5 scored + 1 pretest (`6`) |
| **D4** Eval, Testing, and Debugging | 10% | 3–4 | 6 scored + 1 pretest (`7`) |
| **D5** Model Selection and Optimization | 12% | 4 | 7 scored + 1 pretest (`8`) |
| **D6** Prompt and Context Engineering | 15% | 5 | 9 scored + 1 pretest (`10`) |
| **D7** Security and Safety | 8% | 3 | 5 scored + 1 pretest (`6`) |
| **D8** Tools and MCP | 10% | 3–4 | 6 scored + 1 pretest (`7`) |
| **Total** | **100%** | **35 (60 min)** | **70 (120 min)** |

## Required Header & Quality Checklist
- State target blueprint (`v1.1`, effective Dec 7, 2026), time limit, and passing benchmark (`>= 42 / 60` scored items via `score_mock_exam()` in `cert_diagnostics.py`).
- Every item follows [question-template.md](./question-template.md) with Domain & Main Topic, Why Correct, per-letter Why Other Options Are Incorrect, and Exam Hint.
- All `Select TWO` items include 5 options (`A`–`E`).
- Update `README.md`, `Coverage-Matrix.md`, `SESSION-HANDOFF.md`, and `WORKLOG.md` after adding a mock exam.
