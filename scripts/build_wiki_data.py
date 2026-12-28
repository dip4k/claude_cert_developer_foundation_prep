"""Bundle CCDV-F Markdown guides, scenarios, cheat sheets, and Jupyter notebooks into docs/wiki-data.js."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = ROOT / "docs"

SECTIONS: list[tuple[str, str, list[str]]] = [
    (
        "overview",
        "Overview & Blueprint",
        [
            "README.md",
            "LEARNING-ACTION-PLAN.md",
            "Refreshers/CCDV-F-One-Doc-Master-Notes.md",
            "Exam-Blueprint.md",
            "V1.0-to-V1.1-Delta.md",
            "Coverage-Matrix.md",
            "Error-Notebook.md",
        ],
    ),
    (
        "domains",
        "Domain Study Guides (D1–D8)",
        [
            "Domain-Study-Guides/D1-Agents-and-Workflows.md",
            "Domain-Study-Guides/D2-Applications-and-Integration.md",
            "Domain-Study-Guides/D3-Claude-Code.md",
            "Domain-Study-Guides/D4-Eval-Testing-and-Debugging.md",
            "Domain-Study-Guides/D5-Model-Selection-and-Optimization.md",
            "Domain-Study-Guides/D6-Prompt-and-Context-Engineering.md",
            "Domain-Study-Guides/D7-Security-and-Safety.md",
            "Domain-Study-Guides/D8-Tools-and-MCP.md",
        ],
    ),
    (
        "scenarios",
        "Scenarios & Deep Dives",
        [
            "Scenario-Bank/Question-Analysis-Framework.md",
            "Scenario-Bank/Progressive-Exercises.md",
            "Scenario-Bank/Scenarios.md",
            "Scenario-Bank/Agent-Runtime-Isolation-Deep-Dive.md",
            "Scenario-Bank/Structured-Extraction-Deep-Dive.md",
            "Scenario-Bank/Streaming-Resilience-Context-Deep-Dive.md",
            "Scenario-Bank/Surface-Parity-Model-Lifecycle-Deep-Dive.md",
            "Scenario-Bank/Multi-Turn-Tool-Loop-Escalation-Deep-Dive.md",
            "Scenario-Bank/Claude-Code-SDLC-Deep-Dive.md",
            "Scenario-Bank/Eval-Judge-Diagnosis-Deep-Dive.md",
            "Scenario-Bank/Prompt-Caching-Cost-Deep-Dive.md",
            "Scenario-Bank/Prompt-Grounding-RAG-Deep-Dive.md",
            "Scenario-Bank/Security-Hooks-Isolation-Deep-Dive.md",
            "Scenario-Bank/Tools-MCP-Capability-Deep-Dive.md",
        ],
    ),
    (
        "diagnostics",
        "Diagnostics, Cheat Sheets & Refreshers",
        [
            "Artifact-Diagnostics/Diagnostics.md",
            "Cheat-Sheets/Quick-Reference.md",
            "Cheat-Sheets/Exam-Distractors-and-Lookalikes.md",
            "Cheat-Sheets/Comparison-Matrices.md",
            "Refreshers/Pre-Exam-Refresher.md",
            "Refreshers/Technical-Glossary-and-Checklists.md",
        ],
    ),
    (
        "notebooks",
        "Practice Notebooks (D1–D8)",
        [
            "Notebooks/README.md",
            "Notebooks/D1-Agents-and-Workflows-Practice.ipynb",
            "Notebooks/D2-Applications-and-Integration-Practice.ipynb",
            "Notebooks/D3-Claude-Code-Practice.ipynb",
            "Notebooks/D4-Eval-Testing-and-Debugging-Practice.ipynb",
            "Notebooks/D5-Model-Selection-and-Optimization-Practice.ipynb",
            "Notebooks/D6-Prompt-and-Context-Engineering-Practice.ipynb",
            "Notebooks/D7-Security-and-Safety-Practice.ipynb",
            "Notebooks/D8-Tools-and-MCP-Practice.ipynb",
        ],
    ),
    (
        "labs",
        "Agent Patterns, Diagnostics & Capstone",
        [
            "Agent-Patterns/README.md",
            "Agent-Patterns/workflow_patterns.py",
            "Agent-Patterns/autonomous_and_guarded_agents.py",
            "cert_diagnostics.py",
            "Capstone/README.md",
            "Capstone/assistant.py",
        ],
    ),
]


def _extract_md_title(content: str, fallback: str) -> str:
    for line in content.splitlines():
        if line.startswith("# "):
            title = line.lstrip("#").strip()
            title = re.sub(r"^[^\w`]+", "", title).strip()
            return title.replace("`", "")
    return fallback



_MINOR_WORDS = {"and", "or", "of", "in", "for", "with", "to", "at", "vs.", "vs", "the", "a", "an"}


def _title_case_label(text: str) -> str:
    """Normalize normal words to Title Case while preserving acronyms and version tags."""
    tokens = text.split(" ")
    out: list[str] = []
    for i, tok in enumerate(tokens):
        if not tok:
            continue
        # Preserve tokens with digits, slashes, colons, parens, or existing uppercase acronyms
        if (
            re.match(r"^v\d", tok)
            or re.match(r"^D\d+:", tok)
            or any(c.isupper() for c in tok[1:])
            or "_" in tok
            or (tok.isupper() and len(tok) > 1)
        ):
            out.append(tok)
            continue
        low = tok.lower()
        if 0 < i < len(tokens) - 1 and low in _MINOR_WORDS and not tokens[i - 1].endswith(":"):
            out.append(low)
        elif tok[0].islower() and tok[0].isalpha():
            out.append(tok[0].upper() + tok[1:])
        else:
            out.append(tok)
    return " ".join(out)


def _simplify_sidebar_title(rel: str, raw_title: str) -> str:
    """Keep sidebar titles concise, course-agnostic, and consistently cased."""
    overrides = {
        "README.md": "Suite Home & Quick Start",
        "LEARNING-ACTION-PLAN.md": "Learning Action Plan",
        "Exam-Blueprint.md": "Exam Blueprint",
        "V1.0-to-V1.1-Delta.md": "v1.0 → v1.1 Delta",
        "Pre-Dec-7-to-Dec-7-Delta.md": "Pre-Dec-7 → Dec-7 Delta",
        "Coverage-Matrix.md": "Coverage Matrix",
        "Error-Notebook.md": "Error Notebook",
        "Scenario-Bank/Scenarios.md": "Scenario Bank",
        "Architecture-Scenarios/Scenarios.md": "Architecture Scenarios",
        "Artifact-Diagnostics/Diagnostics.md": "Artifact Diagnostics",
        "Decision-Tradeoffs/Diagnostics.md": "Decision Trade-Offs & Diagnostics",
        "Cheat-Sheets/Quick-Reference.md": "Quick-Reference Cheat Sheet",
        "Cheat-Sheets/Exam-Distractors-and-Lookalikes.md": "Exam Distractors & Look-Alikes",
        "Cheat-Sheets/Comparison-Matrices.md": "Comparison Matrices",
        "Scenario-Bank/Question-Analysis-Framework.md": "Question Analysis Framework",
        "Scenario-Bank/Progressive-Exercises.md": "Progressive Exercises",
        "Refreshers/CCDV-F-One-Doc-Master-Notes.md": "One-Doc Master Notes",
        "Refreshers/CCDV-P-Complete-Exam-Refresher.md": "Complete Exam Refresher",
        "Refreshers/CCAR-P-Complete-Exam-Refresher.md": "Complete Exam Refresher",
        "Refreshers/Pre-Exam-Refresher.md": "Pre-Exam Rapid Refresher",
        "Refreshers/Technical-Glossary-and-Checklists.md": "Technical Glossary & Checklists",
        "Notebooks/README.md": "Notebooks Overview",
        "Agent-Patterns/README.md": "10 Core Agent Patterns",
        "Capstone/README.md": "Capstone Architecture",
    }
    if rel in overrides:
        return overrides[rel]
    title = re.sub(r"^(?:CCDV-F|CCDV-P|CCAR-P|CCAR-F)\s+", "", raw_title).strip()
    title = re.sub(
        r"^(?:Deep-Dive\s+Scenario|Deep-Dive\s+Guide|Cross-Domain\s+Deep[\s-]+Dive):\s*",
        "",
        title,
    ).strip()
    title = re.sub(r"\s*[—–-]\s*Cross-Domain\s+Deep\s+Dive.*$", "", title).strip()
    title = re.sub(r"\s*\((?:CCDV-F|CCDV-P|CCAR-P|CCAR-F)[^)]*\)", "", title).strip()
    title = re.sub(r"\s*\(D\d+[^)]*\)", "", title).strip()
    if rel.startswith("Notebooks/"):
        title = re.sub(r"\s*\(\d+%[^)]*\)", "", title).strip()
    title = re.sub(r"^Domain\s+(\d+):", r"D\1:", title)
    title = re.sub(r"^D(\d+)\s+[—–-]\s+", r"D\1: ", title)
    return _title_case_label(title)


def _parse_notebook(nb_path: Path) -> dict[str, Any]:
    raw = json.loads(nb_path.read_text(encoding="utf-8"))
    cells_out: list[dict[str, Any]] = []
    title = nb_path.stem

    for cell in raw.get("cells", []):
        ctype = cell.get("cell_type", "code")
        source = "".join(cell.get("source", []))
        if ctype == "markdown":
            if title == nb_path.stem:
                for line in source.splitlines():
                    if line.startswith("# "):
                        title = line.lstrip("#").strip()
                        title = re.sub(r"^[^\w`]+", "", title).strip().replace("`", "")
                        break
            cells_out.append({"type": "markdown", "source": source})
        elif ctype == "code":
            outputs_text: list[str] = []
            for out in cell.get("outputs", []):
                if "text" in out:
                    outputs_text.append("".join(out["text"]))
                elif "data" in out and "text/plain" in out["data"]:
                    val = out["data"]["text/plain"]
                    outputs_text.append("".join(val) if isinstance(val, list) else str(val))
            cells_out.append(
                {
                    "type": "code",
                    "source": source,
                    "output": "\n".join(outputs_text).strip(),
                }
            )

    return {
        "kind": "notebook",
        "title": title,
        "cells": cells_out,
    }


def build_wiki_data() -> dict[str, Any]:
    """Collect all configured Markdown and Notebook pages into a structured wiki index."""
    sections_out: list[dict[str, Any]] = []
    pages_by_path: dict[str, dict[str, Any]] = {}

    for sec_id, sec_title, rel_paths in SECTIONS:
        sec_items: list[dict[str, str]] = []
        for rel in rel_paths:
            path = ROOT / rel
            if not path.exists():
                raise FileNotFoundError(f"Wiki source file missing: {rel}")

            if path.suffix == ".ipynb":
                parsed = _parse_notebook(path)
                page_obj: dict[str, Any] = {
                    "path": rel,
                    "sectionId": sec_id,
                    "sectionTitle": sec_title,
                    "kind": "notebook",
                    "title": _simplify_sidebar_title(rel, parsed["title"]),
                    "cells": parsed["cells"],
                }
            elif path.suffix == ".py":
                py_text = path.read_text(encoding="utf-8")
                page_obj = {
                    "path": rel,
                    "sectionId": sec_id,
                    "sectionTitle": sec_title,
                    "kind": "python",
                    "title": path.name,
                    "content": py_text,
                }
            else:
                src_path = (DOCS_DIR / "WIKI-HOME.md") if rel == "README.md" and (DOCS_DIR / "WIKI-HOME.md").exists() else path
                md_text = src_path.read_text(encoding="utf-8")
                title = _extract_md_title(md_text, path.stem)
                page_obj = {
                    "path": rel,
                    "sectionId": sec_id,
                    "sectionTitle": sec_title,
                    "kind": "markdown",
                    "title": _simplify_sidebar_title(rel, title),
                    "content": md_text,
                }

            pages_by_path[rel] = page_obj
            sec_items.append({"path": rel, "title": page_obj["title"], "kind": page_obj["kind"]})

        sections_out.append({"id": sec_id, "title": sec_title, "items": sec_items})

    python_files: dict[str, str] = {}
    for py_rel in [
        "Notebooks/_nb_common.py",
        "cert_diagnostics.py",
        "Agent-Patterns/workflow_patterns.py",
        "Agent-Patterns/autonomous_and_guarded_agents.py",
    ]:
        py_path = ROOT / py_rel
        if py_path.exists():
            python_files[py_rel] = py_path.read_text(encoding="utf-8")

    return {
        "sections": sections_out,
        "pages": pages_by_path,
        "pageCount": len(pages_by_path),
        "pythonFiles": python_files,
    }


def main() -> None:
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    data = build_wiki_data()
    js_path = DOCS_DIR / "wiki-data.js"
    json_text = json.dumps(data, ensure_ascii=False)
    js_path.write_text(f"window.CCDVF_WIKI_DATA = {json_text};\n", encoding="utf-8")
    size_kb = js_path.stat().st_size / 1024
    print(f"Generated wiki-data.js: {data['pageCount']} pages ({size_kb:.1f} KB)")


if __name__ == "__main__":
    main()
