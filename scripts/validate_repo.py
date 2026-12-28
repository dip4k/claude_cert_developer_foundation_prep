"""Lightweight stdlib-only validator for the standalone CCDV-F exam prep repo."""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

REQUIRED_FILES = [
    "README.md",
    "AGENTS.md",
    "GEMINI.md",
    "CLAUDE.md",
    "SESSION-HANDOFF.md",
    "WORKLOG.md",
    "Exam-Blueprint.md",
    "V1.0-to-V1.1-Delta.md",
    "Coverage-Matrix.md",
    "LEARNING-ACTION-PLAN.md",
    "Error-Notebook.md",
    "cert_diagnostics.py",
    "TEMPLATES/question-template.md",
    "TEMPLATES/scenario-template.md",
    "TEMPLATES/study-guide-template.md",
    "TEMPLATES/mock-exam-template.md",
    ".agents/skills/ccdvf-authoring/SKILL.md",
    ".claude/skills/ccdvf-authoring/SKILL.md",
    ".claude/agents/exam-content-author.md",
    ".claude/agents/technical-reviewer.md",
    ".claude/agents/pedagogy-reviewer.md",
    ".claude/agents/blueprint-auditor.md",
]

LINK_RE = re.compile(r"\[[^\]]+\]\(([^)#]+)(?:#[^)]+)?\)")
ABS_PATH_RE = re.compile(r"(?:[A-Za-z]:\\|/Users/|/home/)")


def check_required_files() -> list[str]:
    missing = [rel for rel in REQUIRED_FILES if not (ROOT / rel).exists()]
    return [f"MISSING required file: {rel}" for rel in missing]


def check_markdown_links() -> tuple[list[str], list[str]]:
    errors: list[str] = []
    legacy_warnings: list[str] = []

    for md in sorted(ROOT.rglob("*.md")):
        if ".git" in md.parts:
            continue
        text = md.read_text(encoding="utf-8", errors="ignore")
        rel_md = md.relative_to(ROOT).as_posix()

        # Skip fenced code blocks for link/path checks
        in_fence = False
        for lineno, line in enumerate(text.splitlines(), start=1):
            stripped = line.lstrip()
            if stripped.startswith("```"):
                in_fence = not in_fence
                continue
            if in_fence:
                continue

            for target in LINK_RE.findall(line):
                if target.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                base_dir = ROOT if rel_md == "docs/WIKI-HOME.md" else md.parent
                resolved = (base_dir / target).resolve()
                if not resolved.exists():
                    # Links that escape the repo root are legacy parent-roadmap references
                    try:
                        resolved.relative_to(ROOT)
                    except ValueError:
                        legacy_warnings.append(
                            f"EXTERNAL-PARENT link: {rel_md}:{lineno} -> {target}"
                        )
                    else:
                        errors.append(f"BROKEN link: {rel_md}:{lineno} -> {target}")

            if ABS_PATH_RE.search(line) and rel_md not in {"AGENTS.md", ".claude/agents/blueprint-auditor.md"}:
                if "C:\\Program Files\\ClaudeCode\\" not in line:
                    errors.append(f"ABS-PATH detected: {rel_md}:{lineno}")

    return errors, legacy_warnings


def main() -> int:
    errors = check_required_files()
    link_errors, legacy_warnings = check_markdown_links()
    errors.extend(link_errors)

    print(f"Checked {len(REQUIRED_FILES)} required files.")
    if legacy_warnings:
        print(f"Warnings ({len(legacy_warnings)} legacy parent-roadmap links outside repo root):")
        for item in legacy_warnings[:10]:
            print(f"  - {item}")
        if len(legacy_warnings) > 10:
            print(f"  ... and {len(legacy_warnings) - 10} more")

    if errors:
        print(f"FAILED with {len(errors)} error(s):")
        for err in errors:
            print(f"  - {err}")
        return 1

    print("OK: All required files present and all internal links valid.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
