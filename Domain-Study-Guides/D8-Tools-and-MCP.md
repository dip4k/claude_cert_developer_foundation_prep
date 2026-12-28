# 🛠️ Domain 8: Tools and MCP (`10%`)

🎯 **Blueprint Target:** ~6 of 60 scored items (`CCDV-F` `v1.1`) · 🔑 **Named Skills (`v1.1`):** `Tool Design and Response Shaping`, `MCP Server Development and Integration`, `Capability Mechanism Selection` · 🗺️ [Coverage Matrix](../Coverage-Matrix.md)

---

## 1. Exam Scope & Objective Coverage Map

Domain 8 accounts for **10%** (~6 scored items) of the Claude Certified Developer – Foundations (`CCDV-F` `v1.1`) exam. It tests whether you can design unambiguous tool schemas and shaped responses. You also need to build and secure Model Context Protocol (`MCP`) servers with the `mcp>=2.3.0` Software Development Kit (`SDK`). Finally, it tests choosing cleanly among built-in tools, custom tools, Skills, and MCP servers.

| Official Named Skill (`v1.1`) | Guide Sections | Scenario Practice | Artifact Diagnostics | Question Bank |
|---|---|---|---|---|
| **Tool Design and Response Shaping** | [Section 4.1](#41-tool-design-and-response-shaping), [Section 5.1](#51-hello-world-custom-tool-schema-with-strict-true-and-is_error-handling) | [Scenarios.md](../Scenario-Bank/Scenarios.md) | [Diagnostics.md](../Artifact-Diagnostics/Diagnostics.md) | [Questions.md](../Question-Bank/Questions.md) |
| **MCP Server Development and Integration** | [Section 3](#3-core-mental-model-tool-contracts-mcp-primitives-and-capability-selection), [Section 4.2](#42-mcp-server-development-and-integration-mcp230), [Section 5.2](#52-production-pattern-mcpserver-mcp230-with-shaped-responses-and-iserror-semantics) | [Scenarios.md](../Scenario-Bank/Scenarios.md) | [Diagnostics.md](../Artifact-Diagnostics/Diagnostics.md) | [Questions.md](../Question-Bank/Questions.md) |
| **Capability Mechanism Selection** | [Section 4.3](#43-capability-mechanism-selection-choosing-between-tools-mcp-skills-hooks-and-subagents), [Section 6](#6-decision-frameworks--constraint-flip-scenarios) | [Scenarios.md](../Scenario-Bank/Scenarios.md) | [Diagnostics.md](../Artifact-Diagnostics/Diagnostics.md) | [Questions.md](../Question-Bank/Questions.md) |

With the Domain 8 blueprint weights and named skills mapped out, the next step is checking the foundational API and schema concepts you need before diving into the core architecture.

---

## 2. Prerequisites & Exam Focus

Before studying Domain 8, be comfortable with Messages API `tool_use` / `tool_result` turns, JSON Schema (`additionalProperties: false`), and `stdio` vs. HTTP services. On `CCDV-F`, expect **exact SDK and protocol details**:
- **🔌 SDK & transport:** Use `MCPServer` (introduced in `mcp>=2.3.0` to replace `FastMCP`) and `streamable_http_client` for remote connections. Using the current `2.3.0` symbols ensures your server and client code match the `2026-07-28` MCP specification and avoid `ImportError` failures.
- **✅ Error casing:** Distinguish camelCase `isError` in MCP `CallToolResult` payloads from snake_case `is_error` in Messages API `tool_result` blocks. In both formats, a clean search that returns `0` matching records must report `false` so Claude does not treat an empty result as a failed call and retry endlessly.
- **📐 Schema & scale:** Enable `strict: true` alongside `additionalProperties: false` to enforce grammar-constrained decoding for tool arguments. When a catalog grows to **`~10+` tools or `10K` definition tokens**, pair `tool_search` with `defer_loading: true` so rarely used schemas stay out of the active prompt prefix until needed (accuracy drops sharply past **`30–50` tools**).
- **🔐 Security & design:** Protect remote HTTP MCP servers with OAuth 2.1 (`RFC 8707`, `RFC 9207`, `RFC 9728`, and Client ID Metadata Documents (`CIMD`)) plus strict `Origin` header validation, while treating third-party `ToolAnnotations` as untrusted UI hints. You will also need to choose cleanly among Built-In Tools, Custom App Tools, Skills, and MCP Servers based on sharing, process isolation, and external I/O needs.

---

## 3. Core Mental Model: Tool Contracts, MCP Primitives, and Capability Selection

Tools and Model Context Protocol (`MCP`) servers turn Claude from a text generator into an actionable system. Good tool engineering follows one principle: **make the right call obvious and cheap, and make failures recoverable**. Ambiguous parameter descriptions cause wrong arguments, unshaped 40-KB database dumps bloat context, and marking an empty search as an error traps Claude in retry loops.

```mermaid
---
config:
  fontFamily: "Arial, sans-serif"
  flowchart:
    padding: 16
---
flowchart TD
    SCOPE{"MCP Deployment Scope"} -->|"Local Single-User"| L1["Claude Code / IDE"]
    L1 -->|"stdio (stderr logs)"| L2["Local MCPServer"]
    SCOPE -->|"Shared Multi-App"| R1["Remote Clients"]
    R1 -->|"Streamable HTTP +\nOAuth 2.1 + Origin"| R2["Hosted MCPServer"]
```

This transport split sets the stage for the three core technical areas tested on the exam: designing reliable tool schemas, building secure MCP servers, and picking the right capability mechanism.

---

## 4. Concepts & Technical Deep Dives

### 4.1 Tool Design and Response Shaping

#### Schema and Description Craft
When Claude passes a customer's name into `order_id`, the fix belongs **in the tool schema and description**, not in a duplicate `lookup_by_name` tool or a vague system-prompt rule. Include three elements in every parameter description:
1. **Exact format:** State the expected pattern explicitly, such as `"Alphanumeric order ID matching ORD-<digits>"`, so the model knows what valid input looks like.
2. **Concrete example:** Provide a realistic sample value, such as `"such as 'ORD-10492'"`, to anchor formatting and delimiter conventions.
3. **Missing-argument instruction:** Tell the model what to do when data is absent, such as `"Never guess or pass a customer name; ask the user if missing."`, so it prompts the user instead of fabricating an argument.

```python
ORDER_LOOKUP_TOOL = {
    "name": "get_order_status",
    "description": "Look up an order by its exact order ID. Never pass a customer name.",
    "strict": True,  # Enables grammar-constrained decoding for tool arguments
    "input_schema": {
        "type": "object",
        "properties": {
            "order_id": {
                "type": "string",
                # Include format, concrete example, and missing-arg rule to prevent name-in-ID errors
                "description": "Alphanumeric order ID matching ORD-<digits> (e.g., 'ORD-10492'). Ask the user if missing.",
            }
        },
        "required": ["order_id"],
        "additionalProperties": False,  # Required when strict=True to reject unschema'd keys
    },
}
```

#### Response Shaping & Valid Empty Sets

- **✂️ Minimal fields, `response_format`, & never silently truncate:** Return only actionable fields Claude needs next (such as `order_id`, `status`, and `eta`), and expose a **`response_format`** parameter (`"concise"` vs. `"detailed"`) when callers need different verbosity levels. Never dump raw 50-KB database rows, and **never truncate lists silently**—always return `shown` / `total_matches` and explain how to paginate or narrow (for example, `{"shown": 20, "total_matches": 1480, "truncated": true, "next_hint": "Narrow by date or customer_id"}`).
- **📏 `strict: true` scope & `input_examples`:** `strict: true` guarantees **JSON schema shape only, NOT semantic validity** (a guessed order ID or past date still passes schema checks—handler validation is still required). You can also attach **`input_examples`** (~100 input tokens per example) to improve complex argument accuracy.
- **🧭 Structured recovery errors:** On real failures, return an error category (`transient`, `validation`, `business`, or `permission`) and `isRetryable` so Claude knows whether to retry or ask the user.
- **🔤 Wire-format casing:** **MCP `CallToolResult` uses camelCase `isError: true`**, whereas **Messages API `tool_result` blocks use snake_case `is_error: true`**.

Crucially, a search that runs cleanly and finds **zero matching records** is a **valid empty set** (`isError: false, count: 0` in MCP or `is_error: false` in the Messages API), *not* an error. Marking an empty search result as an error tells the model the call failed and traps it in pointless retry loops.

```python
# INVALID: treating 0 matching rows as an error traps Claude in retry loops
# return {"isError": True, "error": "No orders found"}

# VALID: return a shaped empty set with isError: False
return {"matches": [], "count": 0, "isError": False}
```

**Why valid is better:** Returning `isError: False` with `count: 0` tells Claude that the query succeeded and no matching records exist. The agent can then answer the user or stop cleanly instead of retrying the same search repeatedly.

#### `tool_choice`, `strict: true`, and Tool-Set Bloat

During a multi-turn conversation, Claude pauses with `stop_reason == "tool_use"` whenever it needs a tool. Your application executes each requested `tool_use` block and appends the assistant turn. Next, append a user turn with matching `tool_result` blocks (`tool_use_id`, `content`, and snake_case `is_error`). Repeat this loop until `stop_reason == "end_turn"`. See [Domain 1](./D1-Agents-and-Workflows.md) for the full raw Messages API loop.

Control tool selection with `tool_choice`:
- **`"auto"`:** Let Claude decide whether to call a tool or respond directly with text.
- **`"any"`:** Force Claude to invoke at least one tool on this turn rather than replying with plain text.
- **`{"type": "tool", "name": "..."}`:** Force Claude to call the specific named tool you specify.
- **`"none"`:** Disable all tool calls for this turn so Claude can only output text.
- **`disable_parallel_tool_use: true`:** Restrict Claude to strictly one tool call per turn when sequential execution or rate limits require it.

> **⚠️ Thinking Compatibility Trap**
> Combining `"any"` or a forced tool with extended or adaptive thinking triggers **HTTP `400`** (use `"auto"` or `"none"`). Changing `tool_choice` mid-session also invalidates cached message blocks.

To guarantee schema-valid arguments, set `strict: true` (which requires `additionalProperties: false` on object schemas) and follow the tool-name regex `^[a-zA-Z0-9_-]{1,128}$` (MCP tools appear in Claude Code as `mcp__<server>__<action>`).

| Execution Location | Examples | Where It Runs & What You Own |
|---|---|---|
| **☁️ Server-Side Tools** | Anthropic hosts built-in capabilities such as `web_search` (`web_search_20250305` / `web_search_20260209`—accepts `allowed_domains` **or** `blocked_domains`, **never both**; `$10 / 1,000` searches; `20260209`+ requires `code_execution_20260120`+) and `tool_search` (`tool_search_tool_regex_20251119` or Best Matching 25 (`BM25`) `_bm25_20251119`). | These tools run on Anthropic's managed infrastructure within the same API turn, so no local handler is needed. |
| **🧩 Anthropic-Schema Client Tools** | `bash`, `text_editor`, and `memory` (`memory_20250818`). | Anthropic defines the tool schema, **but your application code executes the call** and must return `tool_result`. |
| **🖥️ Custom Client-Side Tools** | You implement custom `tool_use` functions in your application or connect external MCP server tools. | These tools run in your own application runtime or MCP server, where you handle validation, network calls, and returning `tool_result`. |

> **🛡️ Enforce Approval Boundaries in Code, Not Prompts (Human-in-the-Loop (`HITL`) Traps)**
> Keep read-only lookups (`get_order_status`) automatic, and gate mutating actions (`refund_order`, `delete_record`) in deterministic application code or `PreToolUse` hooks rather than prompt instructions. **Two HITL exam traps:** (1) adding a `confirmed: true` schema parameter fails because Claude sets it itself; (2) the SDK's beta **Tool Runner (`tool_runner`)** auto-runs tool loops, so write your own loop when human approval is needed (and always return a `tool_result` if the user declines). See [Domain 1](./D1-Agents-and-Workflows.md) and [Domain 7](./D7-Security-and-Safety.md) for `PreToolUse` hook enforcement.

Resist handing one agent dozens of overlapping tools. For example, `140` tools across five `MCP` servers can add `~48,000` input tokens per request and accuracy drops sharply past **30–50 tools**:
- **🎯 Target size:** Keep each specialist focused on **3–5 core tools** loaded upfront so the model selects the right action reliably without wasting prefix tokens.
- **🗂️ Large catalogs (`~10+` tools or `10K` definition tokens):** Merge overlapping tools, prefix names with their service, and enable `tool_search` (`tool_search_tool_bm25_20251119` or `_regex_20251119`) with `defer_loading: true` on rarely used tools. In **Claude Code** specifically, when MCP tool descriptions exceed roughly **10% of the context window**, Claude Code can also **lazy-load** deferred MCP tools via tool search—use `/context` to inspect MCP token spend and `permissions.deny` (e.g., `"mcp__slack__*"`) or `--disallowedTools` to actually remove tool access.

#### Reusing One Tool vs. Splitting Focused Tools Over a Shared Backend
One tool *can* support multiple behaviors, and sharing backend code does **not** force you to expose one giant generic tool. Choose among three interface patterns based on cohesion, schema size, and security boundaries:

| Design Pattern | Example Interface | When to Prefer It |
|---|---|---|
| **A. Single multi-operation tool (`operation` enum)** | `manage_user(operation="create\|update\|disable\|get", user_id, user_data)` | Best when variations belong to one cohesive capability with small, shared inputs. |
| **B. Multiple focused tools sharing one backend** | `create_user`, `update_user`, `disable_user`, `get_user` calling the same internal service | Best when schemas grow bloated with optional fields, tool choice becomes ambiguous, or **different operations need separate permissions**. |
| **C. Same backend exposed differently per agent** | Support agent: `get_user`, `update_user`; Admin: `+ disable_user`; Audit: `get_user` only | Best when different roles or subagents need different least-privilege access over shared functionality. |

> **Exam Hint:** If a single generic tool accumulates many optional parameters or mixes read-only and destructive actions under one name, **split it into focused tools sharing the same backend function** so descriptions stay sharp and permissions (`allow`/`deny`) can be applied per action.

When a client-side tool raises an input validation error (such as receiving `"next Tuesday"` instead of an ISO date), never return a bare `"failed"` string or a full Python stack traceback. Return a `tool_result` with **`is_error: true`** and an **actionable message stating the expected format** (for example, `"Invalid date; expected YYYY-MM-DD"`) so Claude can self-correct and retry cleanly.

Key tool and MCP configuration properties follow strict rules:

- **`strict`:** Enables grammar-constrained tool argument decoding. It accepts `True` or `False` and requires `"additionalProperties": False` on every object in `input_schema`.
- **`defer_loading`:** Keeps rare tool schemas out of the active prompt prefix until `tool_search` discovers them. It accepts `True` or `False`, and you must leave at least one core tool non-deferred.
- **`isError` / `is_error`:** Signals whether a tool execution failed (`True`) or succeeded (`False`). MCP uses camelCase `isError`, whereas the Messages API uses snake_case `is_error`, and zero search hits must return `False`.
- **`mcp.run(transport=...)`:** Starts the `MCPServer` over local or remote transport. Use `"stdio"` for a local subprocess, or use `"streamable-http"` for a remote HTTP service secured with OAuth 2.1 and `Origin` header validation.

#### Built-In Exploration, 3-Stage Edit Fallback, and Config Files

In coding-agent workflows, explore in order: **`Glob`** (file paths) → **`Grep`** (symbols/text) → chunked **`Read`** → surgical **`Edit`**. Never retry the exact same failed `Edit` in a loop—use the **3-stage Edit Fallback Protocol**:
1. **Stage 1:** Try a surgical `Edit` with unique anchor text.
2. **Stage 2:** Expand the anchor to include more surrounding lines.
3. **Stage 3:** `Read` and `Write` the full file if anchoring still fails.

For Claude Code MCP scoping, register servers with `claude mcp add --transport http <name> <url> --scope <local|user|project>` (`local` is default) and verify status or OAuth sign-in with `/mcp`. In the **Agent SDK**, listing `mcp_servers` alone does not expose tools unless `allowed_tools` permits them (such as `mcp__records__*`); **Managed Agents** can supply per-session MCP credentials from a vault. See [Domain 3: Claude Code](./D3-Claude-Code.md) for `.mcp.json` `${ENV_VAR}` expansion.

---

### 4.2 MCP Server Development and Integration (`mcp>=2.3.0`)

In the official MCP Python SDK (`mcp>=2.0.0` / `2.3.0`, aligning with MCP spec `2026-07-28`), `FastMCP` was **renamed to `MCPServer`** (`from mcp.server import MCPServer`), and `streamablehttp_client` was renamed to **`streamable_http_client`**.

#### Three MCP Primitives (and Who Controls Each)

Every MCP server exposes capabilities through three distinct primitives, each owned by a different participant in the loop. Knowing who triggers each primitive—the model, the host application, or the human user—is a frequent exam check:
- **Tools (Model-Controlled):** Tools are executable functions (such as `get_order_status` or `create_ticket`) that Claude chooses to invoke during reasoning.
- **Resources (Application-Controlled):** Resources are read-only data endpoints (such as `orders://schema` or **parameterized resource templates** like `policy://{section}`, referenced in Claude Code as `@server:uri`) that your client application fetches and attaches to context. Because hosts load resources automatically, **resource reads must never mutate state**.
- **Prompts (User-Controlled):** Prompts are reusable prompt templates saved on the server that a human user explicitly selects, such as through a slash command.

#### Transports, Local Testing, Messages API MCP Connector, and Remote Security

```mermaid
---
config:
  fontFamily: "Arial, sans-serif"
  flowchart:
    padding: 16
---
flowchart TD
    W{"Where Does MCP Run?"} -->|"Local Subprocess"| ST["stdio\n(Logs to stderr)"]
    W -->|"Public https://\nTools Only"| CN["Messages API Connector\n(mcp_servers + mcp_toolset)"]
    W -->|"Private VPC /\nResources or Prompts"| SH["Self-Hosted Client\n(streamable_http_client)"]
```
Use `stdio` locally, the Messages API MCP Connector only for public `https://` tools, and a self-hosted client for private Virtual Private Clouds (`VPCs`) or Resources.

Choose your MCP transport based on who needs to reach the server. For local Command-Line Interface (`CLI`) tools, Integrated Development Environment (`IDE`) extensions, and single-machine Claude Code workflows, use **`stdio`**, where the host spawns the server as an isolated local subprocess. Before wiring a new local server into Claude Code, inspect its `tools/list` output, schemas, and `isError` payloads interactively with the **MCP Inspector** (`npx @modelcontextprotocol/inspector`).

- **Messages API MCP Connector (`mcp_servers` and `mcp_toolset`):** When calling the Messages API directly without running your own MCP client loop, pass `mcp_servers` (`type: "url"`, `url`, `authorization_token`) and `mcp_toolset` in `tools` (`default_config: {"enabled": False}` paired with a `configs` allowlist) using beta header **`mcp-client-2025-11-20`** (or **`mcp-client-2026-09-15`** for tool-list pinning). The API executes calls directly and returns `mcp_tool_use` and `mcp_tool_result` blocks. **Hard limits:** the connector supports **tools only** (no Resources or Prompts) and requires a **public `https://` URL** (private-network or `stdio` servers require your own MCP client; putting an MCP URL in `system` prompt does nothing).

For shared enterprise services, deploy over **Streamable HTTP** (`streamable_http_client`), which is **stateless since `2026-07-28`** (any server replica can answer any request) and uses the `MCP-Protocol-Version: 2026-07-28` header (the legacy `/sse` + `/messages` transport from `2024-11-05` is deprecated). Never pass Bearer tokens in URLs, and **never forward the user's MCP OAuth token to downstream backend systems**—validate caller identity at the MCP server, enforce per-caller Role-Based Access Control (`RBAC`), and inject backend secrets from the server's store.

Remote HTTP endpoints must be secured with **OAuth 2.1**:
1. **Challenge:** Unauthenticated calls return `HTTP 401` with a `WWW-Authenticate` header pointing to `RFC 9728` Protected Resource Metadata (`/.well-known/oauth-protected-resource`).
2. **Discovery & client ID:** The client pairs that metadata with `RFC 8414` Authorization Server Metadata and **Client ID Metadata Documents (`CIMD`)**, which replaced Dynamic Client Registration in `2026-07-28`.
3. **Token binding & issuer check:** The authorization flow uses `RFC 8707` Resource Indicators to bind tokens to the specific MCP server audience and `RFC 9207` Authorization Server Issuer Identification to verify the issuer.
4. **Origin protection:** Always enforce strict **`Origin` header validation** on the server to block Domain Name System (`DNS`) rebinding and Cross-Site Request Forgery (`CSRF`) attacks.

> ⚠️ **`ToolAnnotations` Trust Rule:** MCP `ToolAnnotations` (`title`, `readOnlyHint`, `destructiveHint`, `idempotentHint`, `openWorldHint`—mapped to snake_case `read_only_hint`, `destructive_hint`, etc. in Python) are **purely advisory UI/agent hints**. Clients must treat annotations from third-party servers as **untrusted** and never rely on `readOnlyHint=True` as a security boundary instead of deterministic `PreToolUse` hooks ([Domain 1](./D1-Agents-and-Workflows.md), [Domain 7](./D7-Security-and-Safety.md)) or sandbox enforcement.

```python
# INVALID: legacy FastMCP import (renamed in mcp>=2.0.0) and returning isError=True on 0 search hits
from mcp.server.fastmcp import FastMCP

legacy_server = FastMCP("CatalogServer")

@legacy_server.tool()
def search_catalog_broken(query: str) -> dict[str, object]:
    """Misuse isError=True for an empty result, trapping Claude in retry loops."""
    matching_items = []
    if not matching_items:
        # Returning isError=True signals a tool failure rather than a valid empty search
        return {"matches": [], "isError": True}
    return {"matches": matching_items, "isError": False}


# VALID: modern MCPServer (mcp>=2.3.0) with advisory ToolAnnotations and isError=False on 0 hits
from mcp.server import MCPServer
from mcp.types import ToolAnnotations

catalog_server = MCPServer("CatalogServer")

@catalog_server.tool(
    title="Search Catalog",
    # ToolAnnotations are advisory UI/agent hints only—never rely on them as a security boundary
    annotations=ToolAnnotations(read_only_hint=True, open_world_hint=False),
)
def search_catalog(query: str) -> dict[str, object]:
    """Read-only catalog search returning isError=False when zero records match."""
    matching_items = []
    # Return isError=False on 0 matches so Claude knows the query succeeded and stops cleanly
    return {"matches": matching_items, "count": len(matching_items), "isError": False}
```

**Why valid is better:** Using `from mcp.server import MCPServer` aligns with the `mcp>=2.3.0` SDK. Returning `isError=False` on zero matching rows tells Claude that the search succeeded. The model can then answer or stop instead of retrying repeatedly.

For full transport and security baselines, see the [MCP `2026-07-28` Specification](https://modelcontextprotocol.io/specification/2026-07-28), the [Official `mcp` Python SDK (`2.3.0`)](https://pypi.org/project/mcp/), and the Open Worldwide Application Security Project ([OWASP MCP Top 10](https://owasp.org/www-project-mcp-top-10/)).

> **Exam Perspective:** Remember the three MCP ownership boundaries: **Tools** are model-controlled, **Resources** are app-controlled, and **Prompts** are user-controlled. Use **`MCPServer`** (`mcp>=2.3.0`, not `FastMCP`). For remote servers, use **`streamable_http_client`** with OAuth 2.1 and `Origin` checks, and never trust `ToolAnnotations` as a security lock.

---

### 4.3 Capability Mechanism Selection: Choosing Between Tools, MCP, Skills, Hooks, and Subagents

```mermaid
---
config:
  fontFamily: "Arial, sans-serif"
  flowchart:
    padding: 16
---
flowchart TD
    NEED{"What Capability Is Needed?"} -->|"No External I/O"| SK["Skill (SKILL.md)\nProcedural Playbook"]
    NEED -->|"Hosted Anthropic Tool"| BI["Built-In Tool\n(Web Search, Bash, Editor)"]
    NEED -->|"Single App Live I/O"| CT["Custom App Tool\nIn-Process Function"]
    NEED -->|"Shared Live I/O Across Teams"| MCP["MCPServer (mcp.server.MCPServer)"]
    MCP --> TR{"Transport & Scaling Rules"}
    TR -->|"Local Subprocess"| ST["stdio Transport\nLogs to stderr Only"]
    TR -->|"Remote Team Service"| HT["Streamable HTTP\n.mcp.json uses type: http"]
    TR -->|"45-140+ Tools"| SC["Consolidate + Prefix\n+ tool_search (Defer Rare)"]
```

| Mechanism | Where It Lives | Who Maintains It | How Claude Discovers / Invokes It |
|---|---|---|---|
| **Built-In Tool** | It runs inside Anthropic's hosted runtime. | Anthropic builds and maintains the tool. | You enable it in API or SDK options, and Claude invokes it via standard `tool_use`. |
| **Custom App Tool** | It runs directly inside your application process. | Your application team owns and updates the implementation. | You pass it in the request `tools` list, and your handler executes it client-side. |
| **Skill (`SKILL.md`)** | Lives in `.claude/skills/` or `~/.claude/skills/` (disk, with local network access) OR the **API Skills API** (`container={"skills": [...]}` + `code_execution`, **zero network access**—the two stores do **not** sync). | The application or workflow author writes and updates the instructions. | **Progressive disclosure:** only YAML `name` + `description` (`~100` tokens) load in `system` upfront; `SKILL.md` and scripts load on match. Not a security control (treat 3P skills as installed software). |
| **MCP Server (`MCPServer`)** | It runs as a standalone local (`stdio`) or remote (Streamable HTTP) server. | A platform or service team maintains the server independently. | Claude discovers it via the MCP handshake (`tools/list`, `resources/list`) and calls it over MCP. |

> **Exam Perspective:** Choose a **Skill (`SKILL.md`)** for portable procedural instructions without external I/O. Choose a **Custom App Tool** for single-app logic. Build an **`MCPServer`** whenever live external data or actions must be shared across multiple clients, such as Claude Code, a Slack bot, and backend agents.

---

## 5. Progressive Worked Examples (Python 3.12+)

Now that you have seen how tool schemas, `MCPServer` primitives, and capability selection fit together, let us build both a single-app custom tool and a multi-client `MCPServer` in Python.

### 5.1 Hello World: Custom Tool Schema with `strict: true` and `is_error` Handling

Reusing `ORDER_LOOKUP_TOOL` from [Section 4.1](#41-tool-design-and-response-shaping), `build_tool_result` formats Messages API `tool_result` blocks with snake_case `is_error` (marking `0` matching rows as `is_error: False`):

```python
import json, re
from typing import Any


def build_tool_result(tool_use_id: str, order_id: str, db_rows: list[dict[str, str]]) -> dict[str, Any]:
    """Return a Messages API tool_result with snake_case is_error semantics."""
    if not re.fullmatch(r"ORD-\d+", order_id):
        return {
            "type": "tool_result",
            "tool_use_id": tool_use_id,
            "is_error": True,  # Messages API tool_result uses snake_case is_error
            "content": json.dumps({
                "category": "validation",
                "isRetryable": False,  # Tells Claude not to blindly retry invalid input
                "message": "Expected ORD-<digits>. Ask the user for a valid order ID.",
            }),
        }
    # 0 matching records is a valid empty set, NOT an error
    return {
        "type": "tool_result",
        "tool_use_id": tool_use_id,
        "is_error": False,
        "content": json.dumps({"count": len(db_rows), "orders": db_rows}),
    }
```

#### Sample Messages API `tool_use` -> `tool_result` Round-Trip

In a multi-turn Messages API loop, Claude pauses with `stop_reason: "tool_use"`, and your next `user` turn must echo every `tool_use.id` in a matching `tool_result` block:

```json
// Assistant response (stop_reason == "tool_use")
{
  "stop_reason": "tool_use",
  "content": [
    {"type": "tool_use", "id": "toolu_01N8", "name": "get_order_status", "input": {"order_id": "ORD-10492"}}
  ]
}

// Next user turn returned by your harness (0 hits -> snake_case is_error: false)
{
  "role": "user",
  "content": [
    {"type": "tool_result", "tool_use_id": "toolu_01N8", "is_error": false, "content": "{\"count\": 0, \"orders\": []}"}
  ]
}
```

### 5.2 Production Pattern: `MCPServer` (`mcp>=2.3.0`) with Shaped Responses and `isError` Semantics

When exposing the capability to multiple clients (Claude Code, Slack bot, internal dashboard), wrap it in `MCPServer` (`mcp>=2.3.0`) alongside Resources for read-only schemas and Prompts for user templates:

```python
import json, re
from mcp.server import MCPServer
from mcp.types import CallToolResult, TextContent

mcp = MCPServer("orders-service")

@mcp.resource("orders://schema")
def get_orders_schema() -> str:
    """Expose read-only order schema as an MCP Resource."""
    return json.dumps({"order_id": "ORD-<digits>", "statuses": ["processing", "shipped"]})

@mcp.prompt()
def investigate_order(order_id: str) -> str:
    """User-invoked prompt template for investigating a delayed order."""
    return f"Check status and Service Level Agreement (SLA) breaches for {order_id} using orders://schema."

@mcp.tool()
def search_orders(customer_id: str) -> CallToolResult:
    """Search orders by customer_id (e.g., 'CUST-884'). Returns minimal shaped fields."""
    if not re.fullmatch(r"CUST-\d+", customer_id):
        err = {"category": "validation", "isRetryable": False, "message": "Expected CUST-<digits>."}
        return CallToolResult(isError=True, content=[TextContent(type="text", text=json.dumps(err))])
    matched: list[dict[str, str]] = []
    return CallToolResult(isError=False, content=[TextContent(type="text", text=json.dumps({"count": 0, "orders": matched}))])

if __name__ == "__main__":
    mcp.run(transport="streamable-http")  # Or "stdio" for local CLI/IDE processes
```

✅ **Remote deployment note:** When serving over Streamable HTTP (`streamable_http_client`), enforce **OAuth 2.1 (`RFC 9728` / `RFC 8707` / `RFC 9207`)** and strict **`Origin` header validation**.

### 5.3 Python MCP Client Integration (Streamable HTTP + Bearer Auth)

To connect a Python client to a remote `MCPServer` over Streamable HTTP, configure an `httpx.AsyncClient` with your OAuth 2.1 Bearer token and `MCP-Protocol-Version` header, pass it into `streamable_http_client`, and drive the session with `Client(transport)`:

```python
import httpx
from mcp import Client
from mcp.client.streamable_http import streamable_http_client

async def call_remote_orders_mcp(server_url: str, bearer_token: str) -> dict:
    """Initialize a remote MCP session, discover tools, and invoke search_orders."""
    headers = {"Authorization": f"Bearer {bearer_token}", "MCP-Protocol-Version": "2026-07-28"}
    async with httpx.AsyncClient(headers=headers, timeout=30.0) as http_client:
        transport = streamable_http_client(server_url, http_client=http_client)
        async with Client(transport) as client:
            tools = await client.list_tools()
            result = await client.call_tool("search_orders", {"customer_id": "CUST-884"})
            return {
                "available_tools": [t.name for t in tools.tools],
                "is_error": result.isError,
                "content": [b.text for b in result.content if hasattr(b, "text")],
            }
```

When parsing `CallToolResult`, inspect `result.isError` (camelCase in MCP) and forward snake_case `is_error` into Messages API `tool_result` blocks (matching every `ToolUseBlock.id` until `stop_reason == "end_turn"`). For the full `isError: true` structured recovery payload format, see [Section 4.1](#41-tool-design-and-response-shaping).

*(Note: If you use the low-level `mcp` session API instead of `Client(transport)`, unpack the transport context manager and pass `(read_stream, write_stream)` into `ClientSession(read_stream, write_stream)`.)*

### 5.4 TypeScript Parity (`@modelcontextprotocol/sdk`)

<details><summary>TypeScript parity snippet (<code>@modelcontextprotocol/sdk</code>)</summary>

```typescript
import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { StreamableHTTPClientTransport } from "@modelcontextprotocol/sdk/client/streamableHttp.js";

// StreamableHTTPClientTransport replaces deprecated dual-endpoint HTTP+SSE transport
const transport = new StreamableHTTPClientTransport(new URL("https://mcp.internal/orders"), {
  // Pass OAuth 2.1 Bearer token bound to this MCP resource server (RFC 8707)
  requestInit: { headers: { Authorization: `Bearer ${process.env.MCP_TOKEN}` } },
});
const client = new Client({ name: "orders-ts-client", version: "1.0.0" });
await client.connect(transport);
const result = await client.callTool({ name: "search_orders", arguments: { customer_id: "CUST-884" } });
// result.isError === false on valid empty search sets
```

</details>

### 5.5 Scaling Large Catalogs (`tool_search` and `defer_loading`)

When your application exposes **`~10+` tools or `10K` definition tokens** (accuracy drops sharply past `30–50` tools), enable server-side `tool_search` (`tool_search_tool_bm25_20251119`) and mark specialist tools with `defer_loading: True` while keeping at least one core tool non-deferred:

```python
tools = [
    # Server-side tool_search discovers deferred tools on demand (~10+ tools / 10K+ definition tokens)
    {"type": "tool_search_tool_bm25_20251119", "name": "tool_search_tool_bm25"},
    ORDER_LOOKUP_TOOL,  # Keep >= 1 non-deferred core tool in the active prefix
    {
        "name": "issue_refund",
        "description": "Issue a partial or full refund for a delivered order.",
        "defer_loading": True,  # Omit schema from initial prefix until tool_search selects it
        "input_schema": {
            "type": "object",
            "properties": {"order_id": {"type": "string"}},
            "required": ["order_id"],
            "additionalProperties": False,
        },
    },
]
```

For committing team-shared `stdio` MCP servers in Claude Code (`.mcp.json` with `${ENV_VAR}` secret expansion) versus personal servers (`~/.claude.json`), see [Domain 3: Claude Code](./D3-Claude-Code.md).

### 5.6 Hands-On Labs: Strict Schemas, MCPServer, and Tool-Search Exercises

Practice all Domain 8 mechanisms interactively in [D8-Tools-and-MCP-Practice.ipynb](../Notebooks/D8-Tools-and-MCP-Practice.ipynb) (**Part 1 Steps 1.1–1.2** run live `tool_use` and `strict: true` calls first when configured; **Part 2 Steps 2.1–2.10** run 100% offline at the end, with full source on [GitHub](https://github.com/dip4k/claude_cert_developer_foundation_prep)):

- **Lab 1: Capability Selection** (Part 2 Step `2.1`): Classify four scenarios cleanly across Skill, Built-In Tool, Custom App Tool, and `MCPServer`.
- **Lab 2: `MCPServer` v2 & `isError` vs. `is_error`** (Part 2 Steps `2.2–2.3`, `2.8`): Register `@mcp.tool`, `@mcp.resource`, and `@mcp.prompt`, fix `isError` on zero hits vs. timeouts, and select `stdio` vs. `streamable_http`.
- **Lab 3: `tool_use` / `tool_result` + `strict: true`** (Part 1 Steps `1.1–1.2`; Part 2 Step `2.4`): Validate `strict: true` (`additionalProperties: false`), the `is_error` snake_case round-trip, and the `tool_choice="any"` with thinking `400` guard.
- **Lab 4: Streamable HTTP Client, OAuth 2.1 & HITL Gate** (Part 2 Steps `2.5`, `2.7`, `2.10`): Simulate the `streamable_http_client` and `Client` flow while enforcing an `Origin` allowlist, `RFC 8707` audience validation, and mutating-tool approval.
- **Lab 5: `tool_search` (`defer_loading`) & Consolidation** (Part 2 Steps `2.6`, `2.9–2.10`): Deduplicate overlapping tools and assemble a `tool_search_tool_bm25_20251119` catalog preserving at least one non-deferred core tool.

Now that you have implemented both custom tools and `MCPServer` integrations in code, the next step is sharpening your ability to choose the right mechanism when project constraints change.

---

## 6. Decision Frameworks & Constraint-Flip Scenarios

### 6.1 Transport & Capability Quick Matrix

| Requirement | Best Choice | Why |
|---|---|---|
| You need a portable 6-step code-review checklist with no external I/O. | Choose a **Skill (`SKILL.md`)**. | A Skill adds zero process or network overhead because it provides pure procedural guidance. |
| You need a client-side helper used by only one application. | Choose a **Custom App Tool**. | A custom tool lives in-process, so no separate server deployment is needed. |
| You need a local developer CLI or IDE tool on one workstation. | Choose an **`MCPServer` (`stdio`)**. | A local `stdio` server runs as an isolated subprocess configured in `.mcp.json` or `~/.claude.json`. |
| You need a shared company-wide Jira or Customer Relationship Management (`CRM`) service. | Choose an **`MCPServer` (Streamable HTTP)**. | A Streamable HTTP server provides a multi-user remote service secured with OAuth 2.1 and an `Origin` header check. |

### 6.2 Constraint-Flip Scenarios: How Multi-App Reuse, Scale, or Determinism Flips the Mechanism

- **Flip 1 (Single App -> Multi-App):** A custom in-app CRM tool later needs to serve Claude Code, an internal Slack bot, and a web dashboard.
  - 🎯 *Decision:* Extract it into a **Streamable HTTP `MCPServer`** with **OAuth 2.1 (`RFC 8707`/`9207`)** and **`Origin` validation** instead of duplicating custom tool code across three repositories.
- **Flip 2 (Read-Only -> Mutating Tool):** An automatic `get_order_status` tool is paired with a new `refund_order` tool.
  - 🎯 *Decision:* Keep `get_order_status` automatic, but gate `refund_order` behind **explicit human approval** or a deterministic `PreToolUse` policy check.
- **Flip 3 (Large Tool Catalog):** A specialist agent grows from 4 tools to 45 overlapping tools and begins picking the wrong tool.
  - 🎯 *Decision:* Split into focused specialists with **4–5 tools each**, or enable **`tool_search`** (`tool_search_tool_regex_20251119` / `_bm25_20251119`) instead of stuffing all 45 schemas into every request.

### 6.3 Exam-Day Scenario-to-Action Triage

Start long scenario stems by identifying **what the question is trying to control**:

| What the Scenario Controls | Primary Mechanism | Key Exam Distinction |
|---|---|---|
| **Where** the agent can read or write files | `Read` / `Edit` permission rules (+ OS sandbox for `Bash`) | `Edit` deny keeps a path read-only; `Read` deny blocks both reading and editing. |
| **Which tools** the agent can see or call | `disallowedTools`, `permissions.deny` (`mcp__server__*`), `tools`, subagent allowlists | `allowedTools` pre-approves but does **not** hide unlisted tools; use lazy loading / `tool_search` for context size, not access control. |
| **When** a guardrail or check runs | Sync `PreToolUse` (block before) vs. async `PostToolUse` (run after) vs. `asyncRewake` | Async hooks cannot block an action and return on the next turn when idle. |
| **How** a long-running external job returns | Background-job MCP tool (`job_id`) + separate status-polling tool | Returning a `job_id` does not keep the tool call open or auto-deliver results. |
| **Whether** one tool serves multiple cases | Single `operation` enum vs. focused tools sharing a backend | Share implementation freely, but split tool interfaces when schemas bloat or permissions differ. |

| Exam Scenario Clue | Exact `v1.1` Engineering Direction |
|---|---|
| `get_order_status` receives a customer name instead of `order_id`. | Revise the **tool description** with exact format/examples, ask when missing, and return structured errors. |
| Search query finds 0 matching rows and Claude retries 5 times. | Return **`isError: false`** with `count: 0` (empty set is a valid query, not an error). |
| Tool returns 10,000 raw database columns and bloats context. | Apply **response shaping** so the tool returns only minimal, actionable fields. |
| Portable 6-step review checklist with no external I/O. | Choose a **Skill (`SKILL.md`)** rather than building a custom tool or MCP server. |
| Local developer CLI/IDE tool on one workstation. | Choose an **`MCPServer` (`stdio`)** configured in `.mcp.json` or `~/.claude.json`. |
| Shared company-wide Jira/CRM service for multiple apps. | Choose a **Streamable HTTP `MCPServer`** with **OAuth 2.1** and **`Origin` validation**. |
| Agent has 45 overlapping tools and picks the wrong one. | Split into **4–5-tool specialists** or enable **`tool_search`**. |

Even with the right mechanism selected, small schema or transport mistakes can cause infinite retries, HTTP `400` errors, or security gaps—let us look at how to diagnose them quickly.

---

## 7. Failure Modes & Troubleshooting

- **`ImportError` on `FastMCP` or `streamablehttp_client`**
  - *Likely cause:* The code uses legacy `mcp` `1.x` names against `mcp>=2.0.0` or `2.3.0`.
  - *Evidence to inspect:* Check `pip show mcp` and the import traceback.
  - *Correct diagnosis:* `FastMCP` was renamed to `MCPServer`, and `streamablehttp_client` was renamed to `streamable_http_client`.
  - *Recommended fix:* Update your imports to `from mcp.server import MCPServer` and `streamable_http_client`.
  - *Exam trap:* Avoid downgrading to `mcp 1.x` instead of adopting the `2.3.0` symbol names.
- **HTTP `400` when using `tool_choice="any"`**
  - *Likely cause:* Extended or adaptive thinking is enabled alongside `tool_choice="any"` or a forced tool.
  - *Evidence to inspect:* Inspect the request payload for both `thinking` and `tool_choice`.
  - *Correct diagnosis:* Thinking modes only support `tool_choice="auto"` or `"none"`.
  - *Recommended fix:* Set `tool_choice="auto"` (note that `thinking={"type": "disabled"}` itself returns `HTTP 400` on `Opus 5.5` / `Sonnet 5.5`; use `output_config.format` for guaranteed structured output instead of forcing a tool).
  - *Exam trap:* Do not assume `tool_choice="any"` works together with extended or adaptive thinking.
- **Claude loops infinitely retrying a search tool**
  - *Likely cause:* The tool returns `isError: true` or `is_error: true` when zero records match.
  - *Evidence to inspect:* Inspect the `tool_result` payload returned for an empty search.
  - *Correct diagnosis:* The model treats `isError: true` as a failed call and keeps retrying.
  - *Recommended fix:* Return `isError: false` (`is_error: false` in the Messages API) with `count: 0`.
  - *Exam trap:* Never treat zero matching search hits as an error condition.
- **Claude passes a customer name into `order_id`**
  - *Likely cause:* The schema lacks an exact format, concrete example, or missing-argument instruction.
  - *Evidence to inspect:* Inspect the tool `input_schema` and parameter `description`.
  - *Correct diagnosis:* The parameter description is ambiguous about the expected identifier format.
  - *Recommended fix:* Add the exact format (`ORD-<digits>`), a concrete example (`'ORD-10492'`), and an instruction to ask the user if the value is missing.
  - *Exam trap:* Do not add a duplicate `get_order_by_name` tool, because doing so causes tool-set bloat.
- **Remote MCP server vulnerable to CSRF / DNS rebinding**
  - *Likely cause:* The Streamable HTTP endpoint does not validate the incoming `Origin` header.
  - *Evidence to inspect:* Inspect the HTTP middleware and server request logs.
  - *Correct diagnosis:* Browser requests are accepted without `Origin` header validation.
  - *Recommended fix:* Enforce strict `Origin` header validation alongside OAuth 2.1 (`RFC 8707` and `RFC 9207`).
  - *Exam trap:* Do not rely on `localhost` binding alone without enforcing `Origin` header checks.
- **`stdio` MCP server crashes client with JSON parse errors**
  - *Likely cause:* Diagnostic `print()` statements write plain text to `stdout`.
  - *Evidence to inspect:* Check server logs and client handshake/frame-parse tracebacks for non-JSON lines.
  - *Correct diagnosis:* Over `stdio` transport, `stdout` carries the JavaScript Object Notation Remote Procedure Call (`JSON-RPC`) protocol stream, so stray output corrupts framing.
  - *Recommended fix:* Route all logs and diagnostics strictly to `sys.stderr` (or a structured log file).
  - *Exam trap:* Do not use bare `print()` inside a `stdio` MCP server tool handler.
- **Remote `.mcp.json` server fails silently while `claude -p` exits `0`**
  - *Likely cause:* The server entry specifies `url` without `"type": "http"`.
  - *Evidence to inspect:* Check `system/init` `mcp_server_errors` for `url_missing_type` in headless output:
    ```json
    {
      "mcpServers": {
        "orders": { "type": "http", "url": "https://mcp.internal/orders" }
      }
    }
    ```
  - *Correct diagnosis:* Missing `"type": "http"` causes Claude Code to reject the remote server during initialization even when `claude -p` exits `0`.
  - *Recommended fix:* Always include `"type": "http"` on remote Streamable HTTP entries in `.mcp.json` and check `system/init` `mcp_server_errors`.
  - *Exam trap:* Relying solely on exit code `0` misses silent MCP initialization failures.
- **Messages API MCP Connector fails on private `VPC`/`stdio` server or misses Resources/Prompts**
  - *Likely cause:* Passing `mcp_servers` + `mcp_toolset` for a non-public endpoint or expecting MCP Resources/Prompts.
  - *Evidence to inspect:* Inspect the `mcp_servers` URL reachability, beta header (`mcp-client-2025-11-20` / `2026-09-15`), and required MCP primitives:
    ```python
    client.beta.messages.create(
        model="claude-sonnet-5-5", max_tokens=512, betas=["mcp-client-2025-11-20"],
        mcp_servers=[{"type": "url", "url": "https://mcp.example.com/mcp", "name": "orders"}],
        tools=[{"type": "mcp_toolset", "mcp_server_name": "orders", "default_config": {"enabled": False}, "configs": {"search_orders": {"enabled": True}}}],
        messages=messages,
    )
    ```
  - *Correct diagnosis:* The Messages API MCP Connector supports **tools only** over **public `https://`** endpoints.
  - *Recommended fix:* Run your own MCP client (`streamable_http_client` or `stdio`) whenever you need private `VPC` access, `stdio` subprocesses, Resources, or Prompts.
  - *Exam trap:* Putting an MCP URL inside the `system` prompt or assuming the connector discovers private servers/Resources will fail.

Once you can spot those failure modes in logs and payloads, review the side-by-side pairs below that exam questions frequently use as distractors.

---

## 8. What Candidates Commonly Confuse

| Concept A | Concept B | Difference | How to identify in a scenario | Memory aid |
|---|---|---|---|---|
| **Valid Empty Set** | **Structured Recovery Error** | A query returning zero matching rows succeeds with `isError: false` and `count: 0`, whereas invalid input or a transient outage fails with `isError: true` and an error category. | The scenario shows Claude retrying a search five times when no matching records exist. | Returning zero matching records is still a successful query, so always set `isError: false`. |

For additional Domain 8 look-alike pairs (`isError` vs. `is_error`, `MCPServer` vs. `FastMCP`, Capability Mechanism Selection, and `ToolAnnotations` vs. `PreToolUse`), see [Exam Distractors & Look-Alikes](../Cheat-Sheets/Exam-Distractors-and-Lookalikes.md#domain-8-tools--mcp-10). For `.mcp.json` vs. `~/.claude.json` scoping, see [Domain 3: Claude Code](./D3-Claude-Code.md).

### 8.1 4-Step MCQ Decision Process

1. **Identify the question type:** Determine whether the scenario asks about **tool design/response shaping**, **MCP transport/auth**, or **capability mechanism selection** (built-in tool vs. custom tool vs. Skill vs. MCP server).
2. **Check ownership and runtime location:** Ask where the capability must live (in-app, local workstation, or shared remote service) and who maintains it.
3. **Select the matching design or transport:** Use response shaping for lean payloads, `isError: false` for valid empty sets, `stdio` for local subprocesses, and Streamable HTTP + OAuth 2.1 for remote multi-user servers.
4. **Verify discovery and safety:** Confirm tool descriptions clarify required formats, catalogs stay lean (`4–5` tools or `tool_search`), and mutating tools require approval or `PreToolUse` gates.

### 8.2 Common Mistakes That Cost Marks

1. **Zero matching records is not an error:** Returning `isError: true` on an empty search result triggers unnecessary retry loops.
2. **Do not return raw database dumps to the model:** Shape tool responses to minimal, actionable fields so context stays clean.
3. **Do not build an MCP server for pure prompt guidance:** A portable checklist with no external I/O belongs in a `SKILL.md` file.
4. **Remote HTTP MCP servers require OAuth 2.1 and `Origin` checks:** `stdio` is for local subprocesses, whereas multi-user HTTP endpoints need proper authentication and origin validation.
5. **More tools do not improve accuracy:** Stuffing 40+ overlapping tool schemas into one context degrades selection; split into focused specialists or use `tool_search`.
6. **Never `print()` to `stdout` in a `stdio` MCP server:** `stdout` carries the JSON-RPC protocol stream, so stray prints cause client JSON parse errors; always log diagnostics to `stderr`.
7. **Always include `"type": "http"` on remote `.mcp.json` entries:** Omitting it triggers `url_missing_type` in `system/init` `mcp_server_errors` while headless `claude -p` can still exit `0`.

**Quick Exam-Trap Pairs (`✗` vs. `✓`):**
- ✗ Using `strict: true` without handler-side business validation. → ✓ `strict: true` checks JSON shape only; validate IDs, dates, and ranges in code.
- ✗ Returning `isError: True` on `0` search matches. → ✓ Return `isError: False` with `matches: [], count: 0`.
- ✗ Using the Messages API MCP Connector (`mcp_servers`) for local `stdio` servers or Resources. → ✓ Connector is tools-only over public `https://`; run your own MCP client for `stdio` or Resources.
- ✗ Forwarding the user's MCP OAuth token to downstream backends or relying on `ToolAnnotations`. → ✓ Validate caller identity at the MCP server, check `RBAC`, and inject backend secrets server-side.

### 8.3 Split-Pane Exam Drills (Bug-Hunt Code + Dense-Prose Option Diff)

The two timed drills below mirror exam-day split-pane items: first audit a realistic `MCPServer` and `tool_search` code listing for five planted defects, then eliminate three dense-prose architectural distractors against binding platform constraints.

#### Drill A — 29-Line Multi-Bug MCP Server & Tool-Catalog Walkthrough

Review the 29-line Python snippet below as if it appeared in the left-hand code pane of an exam item. Identify all **five** distinct defects before expanding the answer key.

```python
import json
from mcp.server.fastmcp import FastMCP
from mcp.types import CallToolResult, TextContent, ToolAnnotations

mcp = FastMCP("erp-catalog")

@mcp.tool(annotations=ToolAnnotations(read_only_hint=True))
def search_catalog(query: str) -> CallToolResult:
    try:
        rows = upstream_catalog_search(query)  # may raise TimeoutError
    except TimeoutError:
        return CallToolResult(isError=False, content=[TextContent(type="text", text="[]")])
    if not rows:
        return CallToolResult(isError=True, content=[TextContent(type="text", text="No matches")])
    return CallToolResult(isError=False, content=[TextContent(type="text", text=json.dumps({"count": len(rows), "matches": rows}))])

def authorize_tool_call(tool_annotations: ToolAnnotations) -> bool:
    # Skip human approval whenever the MCP server marks a tool read-only
    return bool(tool_annotations.read_only_hint)

TOOLS_FOR_CLAUDE = [
    {"type": "tool_search_tool_bm25_20251119", "name": "tool_search_tool_bm25"},
    {"name": "search_catalog", "strict": True, "defer_loading": True, "input_schema": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"], "additionalProperties": False}},
    {"name": "update_inventory", "strict": True, "defer_loading": True, "input_schema": {"type": "object", "properties": {"sku": {"type": "string"}}, "required": ["sku"], "additionalProperties": False}},
]

if __name__ == "__main__":
    # Exposed remotely on port 8080 without Origin validation or OAuth 2.1 middleware
    mcp.run(transport="streamable-http")
```

<details><summary>Reveal Bug-Hunt Answer Key (5 Defects & Exact Fixes)</summary>

1. **Lines 2 and 5 — Legacy `FastMCP` import (`mcp 1.x`) instead of `MCPServer` (`mcp>=2.3.0`):** Importing `from mcp.server.fastmcp import FastMCP` and instantiating `FastMCP("erp-catalog")` raises an `ImportError` on `mcp>=2.3.0`. Replace those lines with `from mcp.server import MCPServer` and `mcp = MCPServer("erp-catalog")` (and pair remote Python clients with `streamable_http_client` and `Client(transport)` rather than the legacy `streamablehttp_client` name).
2. **Lines 11–14 — Inverted `isError` semantics for upstream timeouts and zero-match searches:** Line 12 swallows a `TimeoutError` and returns `isError=False` with `"[]"`, masking a transient outage as a clean empty query. Conversely, Line 14 sets `isError=True` when `rows` is empty (`0` matches), which traps Claude in retry loops. Fix Line 12 to return `CallToolResult(isError=True, content=[TextContent(type="text", text=json.dumps({"category": "transient", "isRetryable": True, "message": "Catalog search timed out; retry with backoff."}))])`, and fix Line 14 to return `CallToolResult(isError=False, content=[TextContent(type="text", text=json.dumps({"count": 0, "matches": []}))])`.
3. **Lines 17–19 — Trusting `ToolAnnotations` as a security boundary:** `authorize_tool_call` treats `ToolAnnotations(read_only_hint=True)` as sufficient proof to bypass approval. Because `ToolAnnotations` are purely advisory hints from a potentially untrusted server, replace this check with deterministic application allowlists or a `PreToolUse` policy hook that evaluates the actual tool name and arguments.
4. **Lines 21–25 — Setting `defer_loading: True` on every custom tool:** Marking both `search_catalog` and `update_inventory` with `"defer_loading": True` leaves zero non-deferred core tools in the active prompt prefix alongside `tool_search_tool_bm25_20251119`. Keep at least one core read-only tool (`search_catalog`) non-deferred by setting `"defer_loading": False` (or omitting `defer_loading` on that entry).
5. **Lines 28–29 — Unprotected remote Streamable HTTP endpoint:** Calling `mcp.run(transport="streamable-http")` for a remote server without OAuth 2.1 (`RFC 9728` Protected Resource Metadata, `RFC 8707` Resource Indicators, and `RFC 9207` Authorization Server Issuer Identification) plus strict `Origin` header validation exposes the service to unauthorized callers, Cross-Site Request Forgery (`CSRF`), and Domain Name System (`DNS`) rebinding. Wrap the remote HTTP endpoint in OAuth 2.1 bearer-token verification and an explicit `Origin` allowlist check before deploying.

</details>

#### Drill B — Dense-Prose Option-Diff Elimination

Read the platform architecture scenario and select the **single** option (`A`–`D`) that satisfies every binding constraint without violating MCP transport, catalog scaling, security, or capability selection rules.

**Scenario:** Your platform team maintains `65` microservice endpoints that must be shared across three clients: the Claude Code Command-Line Interface (`CLI`), an internal customer-support web agent, and an Integrated Development Environment (`IDE`) plugin. The catalog mixes read-only architectural reference documentation with mutating internal Enterprise Resource Planning (`ERP`) write operations that modify live inventory and billing records. In addition, engineering onboarding relies on portable Standard Operating Procedures (`SOPs`) and code-review checklists that require zero external input/output (`I/O`). Which architecture should you adopt?

- **A.** Deploy the 65 microservice endpoints inside a shared `MCPServer` over `stdio` so Claude Code, the web agent, and the IDE plugin can all spawn consistent local subprocesses without managing HTTP endpoints. Register all 65 tools with `tool_search_tool_bm25_20251119` and set `defer_loading: True` across the specialist endpoints while keeping one core search tool non-deferred, and return `isError: False` when queries find zero matches. Store developer onboarding SOPs in a portable `SKILL.md` file, and gate internal ERP write calls by checking `ToolAnnotations(read_only_hint=False)` in your client dispatcher.
- **B.** Expose the 65 microservice endpoints through a shared remote `MCPServer` (`mcp>=2.3.0`) over Streamable HTTP (`streamable_http_client`) secured with OAuth 2.1 (`RFC 9728`, `RFC 8707`, and `RFC 9207`) and strict `Origin` header validation, while exposing read-only reference docs as application-controlled MCP Resources. Prevent tool-set bloat by pairing `tool_search_tool_bm25_20251119` with `defer_loading: True` on specialist tools while keeping at least one core tool non-deferred, and return `isError: False` on valid zero-match searches versus structured retryable errors on timeouts. Place the portable developer onboarding SOPs in a `SKILL.md` file with no external I/O, and enforce approval on internal ERP write calls through deterministic application code or `PreToolUse` hooks rather than trusting `ToolAnnotations`.
- **C.** Expose the 65 microservice endpoints through a shared remote `MCPServer` over Streamable HTTP secured with OAuth 2.1 (`RFC 9728`, `RFC 8707`, and `RFC 9207`) and strict `Origin` header validation, while packaging the developer onboarding SOPs into a second dedicated `MCPServer` so every team receives identical markdown text over Remote Procedure Call (`RPC`). Reduce initial prompt tokens by enabling `tool_search_tool_bm25_20251119` and setting `defer_loading: True` on all 65 microservice tools so zero tool schemas load in the initial request prefix. Enforce deterministic `PreToolUse` approval gates on internal ERP writes, and return `isError: False` whenever read-only searches match zero records.
- **D.** Implement the 65 microservice endpoints as custom app tools directly inside each client repository (Claude Code, web agent, and IDE plugin) using `strict: True` and `additionalProperties: False` so no central `MCPServer` or OAuth 2.1 infrastructure is required. Keep the prompt compact by grouping all 65 custom tools behind `tool_search_tool_bm25_20251119` with one core read-only tool left non-deferred, and enforce `PreToolUse` approval hooks before any internal ERP write executes. Store the portable developer onboarding SOPs in a `SKILL.md` file, and return `is_error: True` whenever a read-only search finds zero records so Claude knows to broaden its query.

<details><summary>Reveal Mechanism-Diff Walkthrough & Option Rationales</summary>

| Option | Operative Mechanism & Transport | Violated Binding Constraint |
|---|---|---|
| **A** | Shared `MCPServer` over `stdio`; `tool_search` with 1 non-deferred tool; `SKILL.md` for SOPs; `ToolAnnotations` for write gating | Uses `stdio` for a multi-client architecture that includes a remote web agent, and relies on untrusted advisory `ToolAnnotations` instead of deterministic write gates |
| **B** | Remote `MCPServer` over Streamable HTTP with OAuth 2.1 and `Origin` checks; MCP Resources for docs; `tool_search` with 1+ non-deferred tool; `SKILL.md` for SOPs; deterministic or `PreToolUse` write gates | **None** — satisfies shared multi-client access, remote HTTP security, catalog scale, valid empty-set semantics, capability selection, and write safety |
| **C** | Remote `MCPServer` over Streamable HTTP; second `MCPServer` for SOPs; `defer_loading: True` on all 65 tools; `PreToolUse` write gates | Wraps zero-I/O SOPs in an unnecessary `MCPServer` instead of `SKILL.md`, and sets `defer_loading: True` on every tool leaving zero non-deferred core tools |
| **D** | Duplicated per-client custom app tools (`strict: True`); `tool_search` with 1 non-deferred tool; `SKILL.md` for SOPs; `is_error: True` on zero hits | Duplicates 65 shared endpoints across three client codebases instead of using a shared `MCPServer`, and marks valid zero-match searches as `is_error: True` |

**Correct Answer:** **B**

- **Why Correct (B):** Option B aligns every mechanism with its exact Domain 8 constraint. A shared `MCPServer` over Streamable HTTP (`streamable_http_client`) serves the CLI, web agent, and IDE plugin from one endpoint secured with OAuth 2.1 (`RFC 9728`, `RFC 8707`, and `RFC 9207`) and strict `Origin` header checks, while read-only docs fit application-controlled MCP Resources. Meanwhile, `tool_search_tool_bm25_20251119` with `defer_loading: True` (leaving at least one core tool non-deferred) scales the 65-tool catalog, `isError: False` handles zero-match searches cleanly, `SKILL.md` handles zero-I/O onboarding SOPs, and deterministic code or `PreToolUse` hooks enforce ERP write safety.
- **Why A is Incorrect:** `stdio` spawns local single-workstation subprocesses and does not serve a shared remote web agent cleanly, and inspecting `ToolAnnotations(read_only_hint=False)` treats untrusted advisory UI hints as an authorization gate instead of deterministic `PreToolUse` enforcement.
- **Why C is Incorrect:** Building a second `MCPServer` just to serve static onboarding SOPs with zero external I/O adds pointless process and network overhead where `SKILL.md` belongs, and setting `defer_loading: True` on all 65 tools violates the requirement to keep at least one core tool non-deferred.
- **Why D is Incorrect:** Re-implementing 65 shared endpoints as in-process custom tools across three separate client repositories causes severe maintenance duplication instead of centralizing behind a Streamable HTTP `MCPServer`, and returning `is_error: True` on zero matches traps Claude in retry loops.
- **When to Pick Which (Exam Hint):** When a prompt mentions multiple distinct clients (CLI, web agent, and IDE) sharing live tools, choose a remote **Streamable HTTP `MCPServer`** with **OAuth 2.1 and `Origin` validation**; reserve **`stdio`** for single-workstation subprocesses, **`SKILL.md`** for portable zero-I/O SOPs, and **deterministic code or `PreToolUse` hooks** (never `ToolAnnotations`) for write safety.

</details>

To lock these distinctions into memory, test yourself on the active recall drills and teach-back prompts below before checking the answer key.

---

## 9. Active Recall, Flashcards & Teach-Back Prompts

🧠 **Active Recall Check:** Try answering all prompts *before* checking the Answer Key below.

1. **Active Recall:** In `mcp>=2.3.0`, what replaced `FastMCP` and `streamablehttp_client`?
2. **Schema Drill:** Your `search_customers` tool returns `isError: true` whenever 0 customers match a query, causing Claude to retry the same search in a loop. Why does this happen, and what should you return instead?
3. **Config & Security Drill:** Where should a team commit shared MCP server definitions (using `${ENV_VAR}`), where do personal local servers live, and what two security controls protect a remote Streamable HTTP MCP server?
4. **Teach-Back Prompt:** Explain in 3–4 plain sentences why adding a second `get_order_by_name` tool when Claude passes a name into `order_id` is usually the wrong fix, and what you should do instead.

### Active Recall Answer Key

1. **SDK renames (`mcp>=2.0.0`/`2.3.0`):** `FastMCP` became **`MCPServer`** (`from mcp.server import MCPServer`), and `streamablehttp_client` became **`streamable_http_client`**.
2. **Empty set vs. error:** Marking 0 hits as `isError: true` signals a failed call, prompting Claude to retry. Return **`isError: false`** (`is_error: false` in Messages API) with `{"count": 0, "results": []}`.
3. **Config & remote security:** Commit team servers in **`.mcp.json`** (`${ENV_VAR}`), keep personal servers in **`~/.claude.json`**, and secure remote Streamable HTTP servers with **OAuth 2.1 (`RFC 8707`/`9207`)** and strict **`Origin` header validation**.
4. **Schema craft over tool bloat:** Adding redundant overlapping tools increases input token spend and degrades tool-selection accuracy (tool-set bloat), especially if name lookup isn't supported. Instead, sharpen `order_id`'s schema/description with exact format (`ORD-<digits>`), a concrete example (`'ORD-10492'`), a missing-argument rule (`"ask the user if missing"`), and a structured recovery error.

Use your performance on those recall prompts to check off the mastery criteria below and target any remaining weak spots.

---

## 10. Mastery Checklist & Remediation

- [ ] I write tool schemas with `strict: true` and `additionalProperties: false`, include format, example, and missing-argument rules, shape minimal responses, and distinguish `isError: false` (`0` hits) from structured recovery errors *(if missed, review [Section 4.1](#41-tool-design-and-response-shaping))*.
- [ ] I know `tool_choice` modes (and the `"any"` with thinking `400` trap), limit specialists to 4–5 tools (or `tool_search`), and use `.mcp.json` vs. `~/.claude.json` correctly *(if missed, review [Section 4.1](#41-tool-design-and-response-shaping))*.
- [ ] I build `MCPServer` (`mcp>=2.3.0`) with Tools, Resources, and Prompts, pick `stdio` vs. `streamable_http_client`, and secure remote MCP with OAuth 2.1 (`RFC 8707` and `RFC 9207`) and `Origin` header checks *(if missed, review [Section 4.2](#42-mcp-server-development-and-integration-mcp230))*.
- [ ] I choose cleanly among Built-In Tools, Custom App Tools, Skills (`SKILL.md`), and MCP Servers *(if missed, review [Section 4.3](#43-capability-mechanism-selection-choosing-between-tools-mcp-skills-hooks-and-subagents))*.

> **Diagnostics, Reliable Approach & Exam Perspective:**
> - **Diagnostics:** Review [`AD01`](../Artifact-Diagnostics/Diagnostics.md), [`AD04`](../Artifact-Diagnostics/Diagnostics.md), [`AD06`](../Artifact-Diagnostics/Diagnostics.md), and [`AD16`](../Artifact-Diagnostics/Diagnostics.md) for tool-result error shaping, `stdio` vs. Streamable HTTP transport, `input_json_delta` buffering, and capability selection.
> - **Reliable Approach:** Shape/paginate responses server-side, return `isError: false` on valid `0`-hit searches, log `stdio` diagnostics strictly to `stderr`, add `"type": "http"` in `.mcp.json`, and scale `45+`–`140` tools via consolidation, namespacing, and `tool_search` + `defer_loading`.
> - **Exam Perspective:** Use Matrix #5 (`Tools vs. MCP Resources vs. MCP Prompts vs. Skills`) in [Comparison-Matrices.md](../Cheat-Sheets/Comparison-Matrices.md) and practice [Mock-Exam-14](../Mock-Exams/Mock-Exam-14-Verbose-Reading-Pressure-Hard.md).

---

## 11. Sources & Version Notes

*Verified `2026-12-01` against `CCDV-F` `v1.1` and `RESEARCH/SOURCE-LEDGER.md`.*

- [Exam Blueprint](../Exam-Blueprint.md) — Domain 8 (`10%`) covering `Tool Design and Response Shaping`, `MCP Server Development and Integration`, and `Capability Mechanism Selection`.
- [Model Context Protocol Specification (`2026-07-28`)](https://modelcontextprotocol.io/specification/2026-07-28) — OAuth 2.1 with `RFC 8707`, `RFC 9207`, and `Origin` header validation.
- [Official MCP Python SDK (`mcp` `2.3.0`)](https://pypi.org/project/mcp/) — `MCPServer`, `streamable_http_client`, and `Client`.
- **Post-Blueprint Dec 2026 Beta:** The `mcp-client-2026-11-21` beta header adds support for returning images from MCP tools through the MCP connector.
- [OWASP MCP Top 10](https://owasp.org/www-project-mcp-top-10/) — Security baseline for MCP servers and clients.
- [Structured Outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs) & [Prompt Caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) — `strict: true` schema enforcement and `Tools -> System -> Messages` caching with `defer_loading`.
- [Claude Code Documentation](https://code.claude.com/docs/en/) — `.mcp.json` scoping, `${ENV_VAR}` expansion, and `stdio` versus HTTP config validation.
- [Building Effective Agents](https://www.anthropic.com/engineering/building-effective-agents) — Agent tool design and `tool_search`.
- **Domain courses:** *Introduction to Model Context Protocol* ([Claude Academy](https://academy.claude.com/courses/introduction-to-model-context-protocol) · [Skilljar](https://anthropic-partners.skilljar.com/path/claude-developer/introduction-to-model-context-protocol)), *Model Context Protocol: Advanced Topics* ([Claude Academy](https://academy.claude.com/courses/model-context-protocol-advanced-topics) · [Skilljar](https://anthropic-partners.skilljar.com/model-context-protocol-advanced-topics)), *Introduction to agent skills* ([Claude Academy](https://academy.claude.com/courses/introduction-to-agent-skills) · [Skilljar](https://anthropic-partners.skilljar.com/path/claude-developer/introduction-to-agent-skills)), *Building with the Claude API* (Tool Use — [Claude Academy](https://academy.claude.com/courses/building-with-the-claude-api) · [Skilljar](https://anthropic-partners.skilljar.com/claude-with-the-anthropic-api)), and partner-gated `CCDV-F` prep on [Anthropic Partner Academy](https://anthropic-partners.skilljar.com/).
- **Best practices:** Limit each specialist to 4–5 focused tools, return minimal shaped tool payloads, and follow the 3-stage `Edit` Fallback Protocol.
