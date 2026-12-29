# 🤖 Deep-Dive Scenario: Agent Runtime, Cloud Parity & Subagent Isolation (`CCDV-F v1.1`)

> 🔗 **Cross-Domain Synthesis:** Unifies `S01`–`S04` (`D1.1`, `D1.2`, `D1.3`) in [`Scenarios.md`](./Scenarios.md) into one end-to-end guide for choosing **workflows vs. agents**, **Managed Agents vs. self-hosted VPC harnesses**, **`ClaudeSDKClient` vs. `query()`**, and **subagent isolation**.

---

## 1. The Big Picture (In Plain English)

Teams building artificial intelligence (AI) agents usually fail in one of two opposite ways:
- **🤖 Over-agentifying:** Teams sometimes force an expensive, unpredictable autonomous loop onto a fixed four-step pipeline that should have stayed deterministic code.
- **🧹 Context pollution:** Teams sometimes dump 100,000 tokens of raw logs into a single agent's memory until it loses track of the original goal and loops forever.

On `CCDV-F v1.1`, you must match **autonomy**, **cloud hosting boundaries**, and **context isolation** to the binding constraint of the use case.

**Everyday Analogy — A General Contractor vs. Crawling Under Every Sink Yourself:**
A general contractor (`orchestrator`) does not personally crawl under every sink with a flashlight to inspect every pipe. Instead, the contractor sends a specialist plumber (`read-only worker subagent`) into the crawlspace and asks for a three-line summary such as `"pipe leak at joint B"`. Keeping raw crawlspace clutter out of the main office prevents the contractor from forgetting the homeowner's original budget and timeline.

- **Domains Tested (`CCDV-F v1.1`):**
  - **Domain 1 (`17%`):** Covers `D1.1` (choosing between workflows and agents, and between Managed Agents and a self-hosted Virtual Private Cloud (`VPC`)), `D1.2` (choosing between `ClaudeSDKClient` and `query()`, plus `HookMatcher` gating), and `D1.3` (subagent isolation, loop termination, `memory_20250818`, and structured recovery errors).

### Top 3 `CCDV-F v1.1` Mistakes to Watch Out For
1. **Assuming `ZDR` satisfies cloud `VPC` data residency:** Zero Data Retention (`ZDR`) only governs *how long* Anthropic retains data on its servers. It does **not** keep model inference inside a Google Cloud Vertex AI or air-gapped `VPC`.
2. **Deploying Claude Managed Agents on Vertex AI, Microsoft Foundry, or under `ZDR` or `HIPAA`:** The `managed-agents-2026-04-01` feature is supported only on the **first-party (`1P`) Anthropic Application Programming Interface (`API`)** and **Amazon Bedrock (AgentCore Public Preview)**. It is **unavailable** on Google Vertex AI, Microsoft Foundry, and air-gapped custom `VPC`s. In addition, both **Zero Data Retention (`ZDR`)** and **Health Insurance Portability and Accountability Act (`HIPAA`)** compliance explicitly disqualify Managed Agents, even when paired with a self-hosted sandbox.
3. **Fixing runaway agent loops with `max_turns=50` or a `1M`-token window:** Larger windows and higher turn limits allow the agent to stuff even more noisy tool outputs into an already polluted conversation history. That makes attention drift and token costs worse instead of solving the failure.

---

## 2. Core Terminology & Study-Guide Anchor

For full `claude-agent-sdk` Software Development Kit (`SDK`) APIs, `HookMatcher` schemas, and cloud-provider capability matrices, see [D1 Study Guide](../Domain-Study-Guides/D1-Agents-and-Workflows.md), [D2 Study Guide](../Domain-Study-Guides/D2-Applications-and-Integration.md), and [Quick-Reference.md](../Cheat-Sheets/Quick-Reference.md). Focus on three scenario-critical distinctions:
- **Deterministic workflow vs. autonomous agent:** Use a deterministic Python workflow whenever the required steps are fixed at design time. Reserve `claude-agent-sdk` autonomous loops for open-ended investigation where the model must decide what to inspect next.
- **`query()` vs. `ClaudeSDKClient`:** Use `query()` for one-off stateless tasks that do not need follow-up turns or persistent session state. Use `ClaudeSDKClient` when you need multi-turn session state, custom `@tool` servers (`mcp__<server>__<tool>` using the Model Context Protocol (`MCP`)), and deterministic `PreToolUse` hooks.
- **Worker subagent isolation:** Delegating noisy log or file searches to a subagent that starts with an empty initial memory `[]` keeps raw output out of the main agent's context window. The subagent returns only a concise summary to the orchestrator, which prevents attention drift.

---

## 3. How the System Works (Runtime & Isolation Flow)

```mermaid
---
config:
  fontFamily: "Arial, sans-serif"
  flowchart:
    padding: 16
---
flowchart TD
    Task["New AI Task"] --> Steps{"Are steps fixed\nat design time?"}
    Steps -->|"Yes"| WF["Deterministic Workflow\n(Python owns flow)"]
    Steps -->|"No (Dynamic)"| Host{"Requires Vertex AI,\nFoundry, or Air-Gap?"}
    Host -->|"Yes"| Self["Self-Hosted Harness\n(claude-agent-sdk in VPC)"]
    Host -->|"No (1P or Bedrock)"| Managed["Claude Managed Agents\n(Zero-ops sandbox)"]
    Self --> Noisy{"Reads huge logs\nor 10+ files?"}
    Managed --> Noisy
    Noisy -->|"Yes"| Sub["Worker Subagent\n(Isolated Context +\nConcise Summary)"]
    Noisy -->|"No"| Loop["Bounded ClaudeSDKClient\n(max_turns + recovery err)"]
```

### Step-by-Step Walkthrough of the Architecture Decision
1. **Choose between a workflow and an agent (`D1.1`):** Start by checking whether the sequence of steps is already known at design time, such as parsing a Portable Document Format (`PDF`) document, checking arithmetic, and inserting a record into a database. When the steps are fixed, implement them as deterministic Python orchestration using `client.messages.create()` or `.parse()` rather than an autonomous agent loop. This approach keeps latency, cost, and error handling predictable because Python controls the execution order instead of asking the model to rediscover the same workflow on every run. If you mistakenly wrap a fixed pipeline in an agent loop, you invite unnecessary tool calls, higher token bills, and non-deterministic failures where the model skips or repeats a required step.
2. **Match the runtime to cloud residency and compliance rules (`D1.1`):** Once you confirm that the task genuinely needs dynamic agent autonomy, check where model inference and data must reside. Workloads running on Google Cloud Vertex AI, Microsoft Foundry, or an air-gapped `VPC`, as well as workloads subject to `ZDR` or `HIPAA`, must use a **self-hosted** `claude-agent-sdk` harness inside your own infrastructure. Claude Managed Agents is supported only on the `1P` Anthropic API and Amazon Bedrock AgentCore Public Preview, and it is explicitly disqualified under `ZDR` and `HIPAA` even if you pair it with a self-hosted sandbox. The classic exam trap here is assuming that enabling `ZDR` on the `1P` API satisfies Vertex AI or `VPC` residency requirements, which fails immediately because retention policy is not the same as where inference runs.
3. **Select the right SDK entrypoint, permissions, and hooks (`D1.2`):** For stateful, multi-turn agent sessions inside your harness, choose `ClaudeSDKClient` rather than the stateless `query()` helper. Attach deterministic safety gates with `HookMatcher(..., on_failure="block")` so that hook errors or policy violations fail closed before a dangerous tool command executes. Use `permission_mode="dontAsk"` for unattended automation where no human operator is present to click approve, and pass `setting_sources=["user", "project", "local"]` whenever project instructions in `CLAUDE.md` must be loaded. A common exam mistake is relying on `allowed_tools` to block specific command arguments (it actually auto-approves tools rather than inspecting arguments) or passing `setting_sources=[]`, which silently disables loading `CLAUDE.md` rules.
4. **Isolate noisy context and bound tool failures (`D1.3`):** Whenever an agent must inspect large logs or ten or more files, offload that search to a read-only worker subagent that starts with empty initial memory `[]` and returns only a concise summary to the orchestrator. This prevents bulky raw tool outputs from polluting the main agent's context window and pushing original instructions out of focus. At the same time, have tools return structured recovery errors with an explicit `action` field, and enforce a repeated-call circuit breaker in Python so the agent stops retrying the same failing arguments. If you skip isolation and try to fix runaway loops by raising `max_turns` or switching to a `1M`-token window, the agent simply accumulates more noisy history, drifts further from the goal, and burns through your budget faster.

---

## 4. Scenario-Specific Deltas: Cloud Parity, Hooks & Recovery Isolation

Rather than duplicating full SDK reference tables (see [D1 Study Guide](../Domain-Study-Guides/D1-Agents-and-Workflows.md) and [D2 Study Guide](../Domain-Study-Guides/D2-Applications-and-Integration.md)), keep these high-frequency exam deltas in mind:
- **Cloud parity trap:** First-party-only betas—including the Files API, Agent Skills, Programmatic Tool Calling, and Managed Agents—are rejected with Hypertext Transfer Protocol (`HTTP`) **`400`** errors on Microsoft Foundry and are unavailable on Google Vertex AI.
- **SDK response parsing trap:** Never index `AssistantMessage.content[0].text` directly because when adaptive thinking is enabled, `content[0]` is a `ThinkingBlock` rather than a text block. Filter blocks with `isinstance(block, TextBlock)` and inspect `ResultMessage.is_error` when the turn finishes.
- **Repeated-failure circuit breaker (`D1.3`):** When a tool fails repeatedly on the exact same arguments, trip a Python counter and return a structured recovery instruction instead of letting the agent waste every remaining turn up to `max_turns`:

```python
import hashlib
from pathlib import Path
from typing import Any

FAILED_CALL_COUNTS: dict[str, int] = {}


def safe_read_log(path: str) -> dict[str, Any]:
    """Read a log tail with a repeated-call circuit breaker and structured recovery error."""
    call_key = hashlib.sha256(f"read_log:{path}".encode()).hexdigest()
    if FAILED_CALL_COUNTS.get(call_key, 0) >= 2:
        return {
            "error": "circuit_breaker_tripped",
            "action": "Stop retrying this path. Call list_logs_in_region or escalate.",
        }
    log_path = Path(path)
    if not log_path.exists():
        FAILED_CALL_COUNTS[call_key] = FAILED_CALL_COUNTS.get(call_key, 0) + 1
        return {
            "error": "file_not_found",
            "action": "Call list_logs_in_region(region='us-east-1') to find valid filenames.",
        }
    return {"path": path, "tail": log_path.read_text(encoding="utf-8")[-2000:]}
```

**Step-by-step code walkthrough:**
- **`FAILED_CALL_COUNTS: dict[str, int] = {}`:** Tracks how many times the agent has failed on each distinct tool-and-argument pair across turns in Python memory. This prevents stateless retry loops where the model forgets or ignores that a call already failed.
- **`call_key = hashlib.sha256(f"read_log:{path}".encode()).hexdigest()`:** Builds a stable, fixed-length fingerprint for the specific `read_log` request and path. Hashing ensures the breaker catches repeated identical arguments even if file paths are very long or contain special characters.
- **`if FAILED_CALL_COUNTS.get(call_key, 0) >= 2:`:** Trips the circuit breaker after two consecutive failures on that same path and returns a structured `circuit_breaker_tripped` error with an explicit `action` instruction. This prevents the runaway-loop bug where an agent repeatedly burns through `max_turns` hammering a missing file.
- **`if not log_path.exists():`:** Increments the failure counter and returns a structured `file_not_found` error that tells the model which recovery tool (`list_logs_in_region`) to call next. Returning an actionable next step instead of a raw stack trace prevents blind guessing on the next turn.
- **`return {"path": path, "tail": log_path.read_text(encoding="utf-8")[-2000:]}`:** Caps the returned log snippet to the final 2,000 characters. Bounding tool output size prevents context pollution where a massive log file crowds out the agent's original goal and system rules.

---

## 5. Cross-Domain Practice Questions

> 💡 For `S01` (workflow vs. agent), `S02` (GCP `VPC` vs. Managed Agents), `S03` (`PreToolUse` hooks), and `S04` (runaway log agent), practice directly in [`Scenarios.md`](./Scenarios.md). Below is a cross-domain synthesis question combining `D1.1`, `D1.2`, and `D1.3`.

### Q1. Self-Hosted Vertex AI Agent With `CLAUDE.md` Rules & `PreToolUse` Gates
A security team deploys an interactive multi-turn incident-triage agent inside a **Google Cloud Vertex AI `VPC`**. The agent must load project rules from `CLAUDE.md`, enforce a fail-closed `PreToolUse` hook blocking `git push`, and safely extract text from `AssistantMessage` when adaptive thinking is enabled. Which configuration is required?

- **A)** Deploy **Claude Managed Agents** (`managed-agents-2026-04-01`) with `query()` and read `AssistantMessage.content[0].text`.
- **B)** Self-host `ClaudeSDKClient` inside a GCP `VPC` container calling `AnthropicVertex`, pass `setting_sources=["user", "project", "local"]`, attach `HookMatcher(matcher="Bash", ..., on_failure="block")`, and filter `AssistantMessage.content` by `isinstance(block, TextBlock)`.
- **C)** Use the `1P` Anthropic API with `ZDR` enabled so GCP `VPC` residency is satisfied, and pass `setting_sources=[]` so `CLAUDE.md` loads faster.
- **D)** Use `allowed_tools=["Bash"]` to block `git push` and raise `max_turns=50` to handle failed commands.

<details>
<summary>Show Answer & Explanation</summary>

- **Domain & Main Topic:** `D1.1` (Cloud Residency), `D1.2` (`ClaudeSDKClient` and Hooks), and `D1.3` (Bounded Execution)
- **Why Correct (`B`):** Because Claude Managed Agents is unavailable on Google Cloud Platform (`GCP`) Vertex AI, the team must self-host `ClaudeSDKClient` inside the `VPC` and call `AnthropicVertex` to keep inference inside the required cloud boundary. Passing `setting_sources=["user", "project", "local"]` ensures that project rules stored in `CLAUDE.md` are actually loaded into the session. Attaching `HookMatcher(matcher="Bash", ..., on_failure="block")` creates a deterministic, fail-closed `PreToolUse` gate that blocks disallowed `git push` commands even if a hook encounters an error. Finally, filtering `AssistantMessage.content` by `isinstance(block, TextBlock)` safely extracts text when adaptive thinking places a `ThinkingBlock` at index `0`.
- **Why Other Options Are Incorrect:**
  - **A is wrong:** This option looks tempting because Managed Agents simplifies deployment and `query()` has a shorter API surface, but Managed Agents is not supported on Vertex AI. In addition, `query()` is meant for stateless one-off tasks rather than interactive multi-turn incident triage, and directly indexing `AssistantMessage.content[0].text` crashes whenever adaptive thinking puts a `ThinkingBlock` first.
  - **C is wrong:** This option looks tempting because `ZDR` sounds like a strong privacy control for regulated teams, yet `ZDR` only controls how long Anthropic retains data on its own servers and does not satisfy GCP `VPC` residency requirements. Passing `setting_sources=[]` also makes the mistake worse because an empty list disables loading `CLAUDE.md` instead of speeding it up.
  - **D is wrong:** This option looks tempting because `allowed_tools` sounds like a permission filter and raising `max_turns` sounds like a way to improve resilience. In practice, `allowed_tools=["Bash"]` auto-approves the `Bash` tool rather than blocking specific arguments like `git push`, and raising `max_turns=50` simply gives a struggling agent more turns to repeat failed commands and pollute its context window.
- **When to Pick Which (Exam Hint):** Choose a self-hosted `ClaudeSDKClient` whenever a prompt requires Google Cloud Vertex AI, Microsoft Foundry, or an air-gapped `VPC`. Always pass `setting_sources` when the agent must load `CLAUDE.md`, attach `HookMatcher(..., on_failure="block")` for deterministic fail-closed command gating, and filter `AssistantMessage.content` by block type whenever adaptive thinking is enabled.

</details>

---

## 6. Self-Check & Exam-Day Memory Hook

**Exam-Day Memory Hook:** *"Match the architecture to the constraint: keep fixed steps in Python, keep regulated clouds self-hosted, gate risky commands fail-closed, isolate noisy reads in subagents, and break retry loops early."*

- **Use a deterministic Python workflow for fixed steps:** When the sequence of operations is known at design time, let Python orchestrate calls to `client.messages.create()` or `.parse()`. This prevents over-agentifying a simple pipeline with unnecessary latency, cost, and non-deterministic skipped steps.
- **Do not confuse `ZDR` with cloud `VPC` residency:** Zero Data Retention only limits how long Anthropic stores data on its servers, so it does not keep inference inside a Google Cloud Vertex AI, Microsoft Foundry, or air-gapped `VPC`. Self-host `claude-agent-sdk` inside your target cloud whenever residency or compliance rules apply.
- **Keep Claude Managed Agents off unsupported clouds and compliance regimes:** `managed-agents-2026-04-01` runs only on the `1P` Anthropic API and Amazon Bedrock AgentCore Public Preview. Choosing Managed Agents for Vertex AI, Microsoft Foundry, `ZDR`, or `HIPAA` workloads is an automatic exam mistake, even when paired with a self-hosted sandbox.
- **Load `CLAUDE.md` explicitly and gate commands deterministically:** Pass `setting_sources=["user", "project", "local"]` so project rules are not silently skipped, and use `HookMatcher(..., on_failure="block")` to enforce fail-closed `PreToolUse` checks. Never rely on `allowed_tools` to reject dangerous command arguments like `git push`.
- **Filter message blocks safely when thinking is enabled:** Always check `isinstance(block, TextBlock)` when reading `AssistantMessage.content`, and inspect `ResultMessage.is_error` at completion. Indexing `content[0].text` directly breaks as soon as a `ThinkingBlock` appears first.
- **Isolate noisy reads and break repeated failures early:** Delegate large logs and multi-file searches to a read-only worker subagent with empty initial memory `[]`, return structured errors containing an `action` field, and stop identical retries with a Python circuit breaker. Raising `max_turns` or expanding the context window only amplifies attention drift and runaway token spend.
