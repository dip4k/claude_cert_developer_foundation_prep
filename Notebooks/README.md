# 📓 `CCDV-F` Interactive Code Practice Notebooks (`v1.1`)

This folder contains **8 domain-aligned Jupyter notebooks** (`.ipynb`) for hands-on code practice across every domain and all **24 named skills** of the **Claude Certified Developer – Foundations (`CCDV-F`)** exam (`v1.1`).

All notebooks are `nbformat 4.5` JSON so they **render directly on GitHub**, and every notebook (`D1`–`D8`) is cleanly split into **two parts** using Python 3.12+ stdlib, [`./_nb_common.py`](./_nb_common.py), and [`../cert_diagnostics.py`](../cert_diagnostics.py):
1. ⚡ **Part 1 — Live API Execution (`ANTHROPIC_API_KEY` Required):** Placed **first** right after initialization so learners with an API key can immediately test real `Anthropic()` SDK patterns (`messages.create`, `stream`, `parse`, `count_tokens`, `cache_control`, `output_config`, and `tool_use`). Uses `_nb_common.init_notebook()` inside Cell 2 (ignoring `.env.example` template values) and prints `[SKIP]` safely when no key is configured.
2. 🧪 **Part 2 — Offline Simulation & Practice Labs (Zero API Key Required):** Grouped cleanly at the **end** of each notebook for zero-cost deterministic practice—focused offline simulators, Spot-the-Bug checks, `unittest`-verified exercises, and Bug-Hunt & Trace Triage labs. Theory tables live in [`../Domain-Study-Guides/D1-Agents-and-Workflows.md`](../Domain-Study-Guides/D1-Agents-and-Workflows.md) through `D8` (mapped in [`../Coverage-Matrix.md`](../Coverage-Matrix.md)) so the notebooks focus purely on runnable code without duplicating guide prose.

> 💡 **Practice Cost Tip:** Keep `ANTHROPIC_MODEL=claude-haiku-5-5` in `.env` while practicing so Live API Mode stays fast and inexpensive.

---

## Standard 6-Part Notebook Structure

Every domain notebook follows the same active-learning arc:
1. **Skill-to-Cell Map & Domain Guide Link** — Exact `v1.1` domain weight, named skills, and direct links to the companion `Domain-Study-Guides/` section (no duplicated theory walls).
2. **Environment & Mode Banner** — `%pip install` + reloadable `.env` setup via `_nb_common.init_notebook()`.
3. **Visual Mental Model** — Compact ASCII flow diagram of the domain's core architecture or lifecycle.
4. **Part 1: Live API Execution (First)** — Self-contained real Anthropic SDK calls (`if not LIVE_MODE` skips safely offline).
5. **Part 2: Offline Verification, Spot-the-Bug & Challenge Labs (At End)** — Streamlined offline diagnostics, `Try It Yourself` exercises, and broken-pipeline debugging drills verified by `unittest`.
6. **2-Question Mini Exam Bridge** — Exam-style 4-option (`A`/`B`/`C`/`D`) items tied to the code you just ran, with `Why Correct`, `Why Other Options Are Incorrect`, and `Exam Hint` inside collapsible `<details>` blocks.

---

## Quick Setup for Live API Mode

1. Copy `.env.example` to `.env` inside this folder (or the repo root):
   ```bash
   cp .env.example .env
   ```
2. Add your key to `.env`:
   ```env
   ANTHROPIC_API_KEY=sk-ant-...
   ANTHROPIC_MODEL=claude-haiku-5-5
   ```
   *(Never commit `.env`—it is already listed in `.gitignore`.)*
3. Run Cell 1 (`%pip install -q ...`) and Cell 2 in Jupyter or VS Code to install dependencies and load your `.env` key.

---

## Domain Notebook Index

| Notebook | Domain & Weight | Key Exam Concepts Practiced |
|---|---:|---|
| [D1-Agents-and-Workflows-Practice.ipynb](./D1-Agents-and-Workflows-Practice.ipynb) | **D1 (17%)** | Workflows vs. agents, orchestrator-subagent context isolation, `PreToolUse` / `PostToolUse` hooks (`deny > defer > ask > allow`), `ClaudeSDKClient`, `stop_reason` loop |
| [D2-Applications-and-Integration-Practice.ipynb](./D2-Applications-and-Integration-Practice.ipynb) | **D2 (20%)** | Messages API, Vision & Files API (`client.files.*`, GA), SSE streaming (`message_delta` / `message_stop`), `429` retry vs. spend cap, Batch API (`50%` discount, `100k` / `256 MB`, no ZDR), SDLC config |
| [D3-Claude-Code-Practice.ipynb](./D3-Claude-Code-Practice.ipynb) | **D3 (8%)** | `CLAUDE.md` & `settings.json` precedence, `.claude/rules/*.md` (`paths:`), permission modes, built-in commands (`/compact`, `/clear`), `--allowedTools` vs. `--tools`, `SKILL.md` (`context: fork`), `.mcp.json` |
| [D4-Eval-Testing-and-Debugging-Practice.ipynb](./D4-Eval-Testing-and-Debugging-Practice.ipynb) | **D4 (10%)** | Golden-set regression vs. behavioral checks, 2-pass LLM-as-judge calibration & agreement, failure-mode diagnosis (integration vs. model layer), fresh-instance review |
| [D5-Model-Selection-and-Optimization-Practice.ipynb](./D5-Model-Selection-and-Optimization-Practice.ipynb) | **D5 (12%)** | Adaptive thinking + `effort`, assistant prefill guard, model tier routing, single/layered/rolling prompt-cache breakpoints & token floors, cost-driver math (`1.25x` write / `0.1x` read / `0.5x` batch) |
| [D6-Prompt-and-Context-Engineering-Practice.ipynb](./D6-Prompt-and-Context-Engineering-Practice.ipynb) | **D6 (15%)** | Tool-output pruning vs. compaction (`compact-2026-01-12` vs. `compact-2026-09-04`), zero- vs. few-shot, strict structured outputs (`output_config.format`), defensive parsing, grounded citations & `<= 80k` full-context vs. RAG |
| [D7-Security-and-Safety-Practice.ipynb](./D7-Security-and-Safety-Practice.ipynb) | **D7 (8%)** | Trust boundaries & indirect prompt injection, `PreToolUse` path-traversal/SSRF guardrails, least privilege, server-side API key proxying, workspace vs. admin keys |
| [D8-Tools-and-MCP-Practice.ipynb](./D8-Tools-and-MCP-Practice.ipynb) | **D8 (10%)** | Tool schema & `strict: true`, response shaping, tool-set bloat, `isError` (MCP) vs. `is_error` (API), `MCPServer` v2 (`@mcp.tool`/`@mcp.resource`/`@mcp.prompt`), `stdio` vs. Streamable HTTP |
