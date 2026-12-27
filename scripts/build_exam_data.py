"""Parse CCDV-F Markdown question bank and mock exams into static web data."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = ROOT / "docs"

DOMAIN_NAMES: dict[str, str] = {
    "D1": "Agents and Workflows",
    "D2": "Applications and Integration",
    "D3": "Claude Code",
    "D4": "Eval, Testing, and Debugging",
    "D5": "Model Selection and Optimization",
    "D6": "Prompt and Context Engineering",
    "D7": "Security and Safety",
    "D8": "Tools and MCP",
}

DOMAIN_HEADING_RE = re.compile(r"^###\s+Domain\s+(\d+)\b")
QUESTION_START_RE = re.compile(
    r"^\*\*(?P<id>[MQ]\d+)(?:\s*\((?P<domain>D\d+)\))?\.\*\*\s*(?P<rest>.*)$"
)
OPTION_RE = re.compile(r"^-\s+(?P<letter>[A-E])\.\s+(?P<text>.+)$")
ANSWER_HEADER_RE = re.compile(
    r"^-\s+\*\*(?P<id>[MQ]\d+):\s*(?P<ans>[A-E](?:\s*,\s*[A-E])*)\*\*\s*(?:—\s*(?P<topic>.+))?$"
)
INCORRECT_ITEM_RE = re.compile(r"^\s*-\s+\*\*(?P<letter>[A-E]):\*\*\s*(?P<text>.+)$")


def _clean_title(raw_heading: str) -> str:
    """Strip leading '# ' and emoji prefix from a Markdown H1 title."""
    title = raw_heading.lstrip("#").strip()
    title = re.sub(r"^[^\w`]+", "", title).strip()
    return title.replace("`", "")


def _infer_time_limit(item_count: int, title: str) -> int:
    """Infer recommended time limit in minutes from title or item count."""
    match = re.search(r"(\d+)\s*Minutes?", title, re.IGNORECASE)
    if match:
        return int(match.group(1))
    if item_count >= 65:
        return 120
    if item_count >= 30:
        return 60
    return 55


_GENERIC_CODE_TOKENS = {
    "True", "False", "None", "dict", "list", "str", "int", "float", "bool",
    "json", "type", "text", "name", "role", "user", "assistant", "system",
    "content", "messages", "model", "tools", "tool_use", "tool_result",
    "max_tokens", "stop_reason", "end_turn", "HTTP", "JSON", "client",
    "response", "result", "error", "data", "value", "items", "status",
    "citations", "document", "source", "enabled", "trigger", "judge",
    "auto", "adaptive", "base64", "high", "medium", "low", "ephemeral",
    "claude-sonnet-5-5", "claude-haiku-5-5", "claude-opus-5-5",
    "claude-sonnet-5-6", "claude-opus-4-7", "claude-sonnet-4-5-20250929",
}


def _split_scenario_context(shared_ctx: str) -> tuple[str, str]:
    """Separate scenario narrative prose from fenced code/trace blocks."""
    if not shared_ctx:
        return "", ""
    code_blocks: list[str] = []

    def _collect(match: re.Match[str]) -> str:
        code_blocks.append(match.group(0).strip())
        return ""

    prose = re.sub(r"```[\w-]*\n[\s\S]*?```", _collect, shared_ctx).strip()
    prose = re.sub(r"\n{3,}", "\n\n", prose)
    return prose, "\n\n".join(code_blocks)


def _question_requires_code(prompt: str, code_str: str) -> bool:
    """Return True when the question stem actually inspects symbols, lines, or traces in code_str."""
    if not code_str.strip():
        return False
    symbols: set[str] = set()
    for match in re.finditer(
        r"\b(?:async\s+)?def\s+([a-zA-Z_]\w+)|\bclass\s+([a-zA-Z_]\w+)|^([A-Z][A-Z0-9_]{3,})\s*=|([a-zA-Z_]\w{2,}\.(?:py|json|sh|md|yaml|yml|jsonl))\b",
        code_str,
        re.M,
    ):
        for grp in match.groups():
            if grp and grp not in _GENERIC_CODE_TOKENS:
                symbols.add(grp)
    for match in re.finditer(r'"([a-zA-Z_][a-zA-Z0-9_.-]{3,})"', code_str):
        val = match.group(1)
        if val not in _GENERIC_CODE_TOKENS and not val.startswith("claude-"):
            symbols.add(val)
    for match in re.finditer(r"^([a-z_][a-z0-9_]{3,})\s*=", code_str, re.M):
        val = match.group(1)
        if val not in _GENERIC_CODE_TOKENS:
            symbols.add(val)

    for sym in symbols:
        if re.search(rf"(?<![A-Za-z0-9_]){re.escape(sym)}(?![A-Za-z0-9_])", prompt):
            return True
    for bt in re.findall(r"`([^`]{4,})`", prompt):
        if bt not in _GENERIC_CODE_TOKENS and bt in code_str:
            return True
    if re.search(
        r"\bsnippet\b|\bworker module\b|\bcode above\b|\bscript above\b|\bshown above\b|\bin the code\b|\bline[s]?\s+\d+",
        prompt,
        re.I,
    ):
        return True
    return False


def parse_exam_markdown(md_path: Path, exam_id: str) -> dict[str, Any]:
    """Parse a single Question-Bank or Mock-Exam Markdown file."""
    text = md_path.read_text(encoding="utf-8")
    lines = text.splitlines()

    title = md_path.stem
    for line in lines:
        if line.startswith("# "):
            title = _clean_title(line)
            break

    questions: list[dict[str, Any]] = []
    answers_meta: dict[str, dict[str, Any]] = {}

    current_domain = "Unknown"
    current_case_title: str | None = None
    case_study_lines: list[str] = []
    collecting_case_study = False
    current_q: dict[str, Any] | None = None
    in_answer_section = False
    in_fence = False

    # State for answer key parsing
    current_ans_id: str | None = None
    current_ans_sub: str | None = None  # "why_correct" | "why_incorrect" | "hint"

    def flush_question() -> None:
        nonlocal current_q
        if current_q is not None:
            prompt_text = "\n".join(current_q.pop("_prompt_lines")).strip()
            current_q["prompt"] = prompt_text
            questions.append(current_q)
            current_q = None

    for line in lines:
        stripped = line.strip()

        if not in_answer_section and stripped.startswith("```"):
            in_fence = not in_fence
            if collecting_case_study:
                case_study_lines.append(line)
            elif current_q is not None:
                if current_q["options"]:
                    last_key = list(current_q["options"].keys())[-1]
                    current_q["options"][last_key] += "\n" + line
                else:
                    current_q["_prompt_lines"].append(line)
            continue

        if not in_answer_section and in_fence:
            if collecting_case_study:
                case_study_lines.append(line)
            elif current_q is not None:
                if current_q["options"]:
                    last_key = list(current_q["options"].keys())[-1]
                    current_q["options"][last_key] += "\n" + line
                else:
                    current_q["_prompt_lines"].append(line)
            continue

        if not in_fence and re.match(
            r"^##\s+.*Answer Key\b",
            stripped,
        ):
            collecting_case_study = False
            flush_question()
            in_answer_section = True
            continue

        if in_answer_section and stripped.startswith("## "):
            break

        if not in_answer_section:
            dom_match = DOMAIN_HEADING_RE.match(stripped)
            if dom_match:
                flush_question()
                current_domain = f"D{dom_match.group(1)}"
                current_case_title = None
                case_study_lines = []
                collecting_case_study = False
                continue

            if re.match(r"^###\s+Case Study\b", stripped):
                flush_question()
                current_case_title = stripped.lstrip("#").strip()
                case_study_lines = []
                collecting_case_study = True
                continue

            q_match = QUESTION_START_RE.match(stripped)
            if q_match:
                collecting_case_study = False
                flush_question()
                q_id = q_match.group("id")
                dom = q_match.group("domain") or current_domain
                rest = q_match.group("rest").strip()
                multi = bool(re.search(r"\*\(Select TWO\)\*", rest, re.IGNORECASE))
                rest = re.sub(r"^\*\(Select TWO\)\*\s*", "", rest, flags=re.IGNORECASE)
                shared_ctx = "\n".join(case_study_lines).strip()
                current_q = {
                    "id": q_id,
                    "domain": dom,
                    "domainName": DOMAIN_NAMES.get(dom, dom),
                    "multiSelect": multi,
                    "caseTitle": current_case_title or "",
                    "sharedContext": shared_ctx,
                    "_prompt_lines": [rest] if rest else [],
                    "options": {},
                }
                continue

            if collecting_case_study:
                if stripped == "---":
                    continue
                case_study_lines.append(line)
                continue

            opt_match = OPTION_RE.match(stripped)
            if opt_match and current_q is not None:
                letter = opt_match.group("letter")
                current_q["options"][letter] = opt_match.group("text").strip()
                continue

            if stripped == "---" and current_q is not None:
                flush_question()
                continue

            if current_q is not None:
                if current_q["options"]:
                    # Continuation of last option if indented or non-empty
                    if stripped:
                        last_key = list(current_q["options"].keys())[-1]
                        current_q["options"][last_key] += " " + stripped
                else:
                    current_q["_prompt_lines"].append(line)
        else:
            # Parsing answer key & rationales
            ans_match = ANSWER_HEADER_RE.match(stripped)
            if ans_match:
                current_ans_id = ans_match.group("id")
                ans_letters = [a.strip() for a in ans_match.group("ans").split(",")]
                topic = (ans_match.group("topic") or "").strip().strip("*")
                answers_meta[current_ans_id] = {
                    "answer": sorted(ans_letters),
                    "topic": topic,
                    "whyCorrect": "",
                    "whyIncorrect": {},
                    "examHint": "",
                }
                current_ans_sub = None
                continue

            if current_ans_id is None:
                continue

            meta = answers_meta[current_ans_id]
            if "**Why Correct:**" in stripped:
                current_ans_sub = "why_correct"
                after = stripped.split("**Why Correct:**", 1)[1].strip()
                meta["whyCorrect"] = after
            elif "**Why Other Options Are Incorrect:**" in stripped:
                current_ans_sub = "why_incorrect"
            elif "**When to Pick Which (Exam Hint):**" in stripped:
                current_ans_sub = "hint"
                after = stripped.split("**When to Pick Which (Exam Hint):**", 1)[1].strip()
                meta["examHint"] = after
            elif current_ans_sub == "why_incorrect":
                inc_match = INCORRECT_ITEM_RE.match(line)
                if inc_match:
                    meta["whyIncorrect"][inc_match.group("letter")] = inc_match.group("text").strip()
                elif stripped.startswith("- ") or stripped:
                    if meta["whyIncorrect"]:
                        last_letter = list(meta["whyIncorrect"].keys())[-1]
                        meta["whyIncorrect"][last_letter] += " " + stripped.lstrip("- ").strip()
            elif current_ans_sub == "why_correct" and stripped:
                meta["whyCorrect"] = (meta["whyCorrect"] + " " + stripped).strip()
            elif current_ans_sub == "hint" and stripped:
                line_clean = stripped.lstrip("- ").strip()
                meta["examHint"] = (meta["examHint"] + "\n" + line_clean).strip()

    flush_question()

    # Merge answer metadata into questions & validate
    for q in questions:
        qid = q["id"]
        if qid not in answers_meta:
            raise ValueError(f"{md_path.name}: Missing answer key entry for {qid}")
        if len(q["options"]) < 4:
            raise ValueError(f"{md_path.name}: {qid} has fewer than 4 options ({len(q['options'])})")
        meta = answers_meta[qid]
        if q["multiSelect"] and len(meta["answer"]) != 2:
            raise ValueError(f"{md_path.name}: {qid} is Select TWO but answer has {meta['answer']}")
        q.update(meta)
        scenario_prose, scenario_code = _split_scenario_context(q.get("sharedContext", ""))
        q["scenarioProse"] = scenario_prose
        q["scenarioCode"] = scenario_code
        q["requiresCode"] = _question_requires_code(q["prompt"], scenario_code)

    return {
        "id": exam_id,
        "source": md_path.relative_to(ROOT).as_posix(),
        "title": title,
        "timeLimitMinutes": _infer_time_limit(len(questions), title),
        "questionCount": len(questions),
        "questions": questions,
    }


def build_all_exams() -> dict[str, Any]:
    """Build the full dataset from Question-Bank and Mock-Exams."""
    sources: list[tuple[str, Path]] = [
        ("question-bank", ROOT / "Question-Bank" / "Questions.md"),
        ("mock-1", ROOT / "Mock-Exams" / "Mock-Exam-1.md"),
        ("mock-2", ROOT / "Mock-Exams" / "Mock-Exam-2.md"),
        ("mock-3", ROOT / "Mock-Exams" / "Mock-Exam-3.md"),
        ("mock-4", ROOT / "Mock-Exams" / "Mock-Exam-4.md"),
        ("mock-5", ROOT / "Mock-Exams" / "Mock-Exam-5.md"),
        ("mock-6", ROOT / "Mock-Exams" / "Mock-Exam-6.md"),
        ("mock-7", ROOT / "Mock-Exams" / "Mock-Exam-7-Full-Length.md"),
        ("mock-8", ROOT / "Mock-Exams" / "Mock-Exam-8-Full-Length-Hard.md"),
        ("mock-9", ROOT / "Mock-Exams" / "Mock-Exam-9-Troubleshooting-Hard.md"),
        ("mock-10", ROOT / "Mock-Exams" / "Mock-Exam-10-Shared-Scenarios-Hard.md"),
        ("mock-11", ROOT / "Mock-Exams" / "Mock-Exam-11-Split-Pane-Code-Prose-Hard.md"),
        ("mock-12", ROOT / "Mock-Exams" / "Mock-Exam-12-Full-Length-Split-Pane-Sim.md"),
        ("mock-13", ROOT / "Mock-Exams" / "Mock-Exam-13-Dec-2026-Deep-Scenarios-Hard.md"),
        ("mock-14", ROOT / "Mock-Exams" / "Mock-Exam-14-Verbose-Reading-Pressure-Hard.md"),
    ]

    exams = [parse_exam_markdown(path, eid) for eid, path in sources]
    total_questions = sum(e["questionCount"] for e in exams)
    return {
        "version": "CCDV-F v1.1",
        "passingScore": 720,
        "scaleMin": 100,
        "scaleMax": 1000,
        "domains": DOMAIN_NAMES,
        "totalQuestions": total_questions,
        "exams": exams,
    }


def main() -> None:
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    data = build_all_exams()

    json_path = DOCS_DIR / "exams-data.json"
    js_path = DOCS_DIR / "exams-data.js"

    json_text = json.dumps(data, indent=2, ensure_ascii=False)
    json_path.write_text(json_text + "\n", encoding="utf-8")
    js_path.write_text(f"window.CCDVF_EXAMS_DATA = {json_text};\n", encoding="utf-8")

    print(f"Generated {len(data['exams'])} exams ({data['totalQuestions']} total questions):")
    for exam in data["exams"]:
        print(f"  - {exam['id']}: {exam['questionCount']} items ({exam['timeLimitMinutes']} min) -> {exam['source']}")


if __name__ == "__main__":
    main()
