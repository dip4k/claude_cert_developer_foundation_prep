# CLAUDE.md — Claude Code Entry Point

Follow [AGENTS.md](./AGENTS.md) as the shared operating contract for this repository.

## Authoritative References
- **Overview & layout:** [README.md](./README.md)
- **Active blueprint (`v1.1`):** [Exam-Blueprint.md](./Exam-Blueprint.md) and [Coverage-Matrix.md](./Coverage-Matrix.md)
- **Live state & log:** [SESSION-HANDOFF.md](./SESSION-HANDOFF.md) and [WORKLOG.md](./WORKLOG.md)
- **Authoring skill:** [.claude/skills/ccdvf-authoring/SKILL.md](./.claude/skills/ccdvf-authoring/SKILL.md)
- **Templates:** [TEMPLATES/](./TEMPLATES/)

## Claude Code Subagents (`.claude/agents/`)
- **Read-only reviewers:** `technical-reviewer`, `pedagogy-reviewer`, `blueprint-auditor`
- **Scoped writer:** `exam-content-author`

Keep `CLAUDE.md` concise. Put detailed rules in `AGENTS.md`, procedures in `.claude/skills/`, and formats in `TEMPLATES/`.
