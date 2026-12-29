# 🛠️ Deep-Dive Scenario: Tools, MCP Servers & Capability Selection (`CCDV-F v1.1`)

> 🔗 **Cross-Domain Synthesis:** Covers **Domain 8 (`D8.1`–`D8.3`, `10%`)**, unifying `S22` in [`Scenarios.md`](./Scenarios.md) with `MCPServer` v2 (`mcp>=2.0.0`), Streamable Hypertext Transfer Protocol (`HTTP`) authentication (Open Authorization `OAuth 2.1` and `Origin` validation), tool response shaping, `isError` versus `is_error`, `tool_search`, and choosing between Built-in Tools, Custom Tools, Skills, and Model Context Protocol (`MCP`) with Python 3.12+ examples.

---

## 1. The Big Picture (In Plain English)

When multiple Claude applications (such as a web helpdesk, a Slack bot, and Claude Code) share one internal backend Application Programming Interface (`API`), three mistakes dominate:
- **🔁 Duplicated wrappers:** Teams rebuild the same custom tool code inside every repository instead of sharing one server.
- **🌊 Bloated payloads:** Tools return `45-KB` raw database rows that flood the context window and raise token costs.
- **🕰️ Legacy imports:** Developers copy deprecated `mcp 1.x` names (`FastMCP` and `streamablehttp_client`) into projects running `mcp>=2.0.0`.

**Everyday Analogy — A Shared Utility Socket vs. Re-Wiring Every Appliance:**
A procedural checklist (`SKILL.md`) works like a paper instruction manual. A custom tool inside one app works like a hard-wired power cord. An **`MCPServer`** works like a standardized wall outlet with a built-in circuit breaker (`OAuth 2.1` authentication and `Origin` header validation) that any authorized Claude application can plug into cleanly.

- **Domains Tested (`CCDV-F v1.1` — Claude Certified Developer – Foundations):**
  - **Domain 8 (`10%`):** `D8.1` covers tool schemas, `strict: true`, response shaping, recovery errors, `isError` versus `is_error`, and `tool_search`. `D8.2` covers `MCPServer` v2, standard input/output (`stdio`) versus Streamable HTTP, and `OAuth 2.1` with `Origin` checks. `D8.3` covers choosing among Built-in Tools, Custom Tools, Skills, and `MCP`.

### Top 3 `CCDV-F v1.1` Mistakes to Watch Out For
1. **Using legacy `mcp 1.x` imports on `mcp>=2.0.0`:** `FastMCP` was replaced by **`MCPServer`** (`from mcp.server import MCPServer`), and `streamablehttp_client` was replaced by **`streamable_http_client`** (with an underscore). Copying older `1.x` examples causes immediate import failures.
2. **Returning `isError: True` when a valid search finds `0` rows:** An empty search result (for example, `{"matches": []}`) is a **normal, valid result** (`isError: False` in `MCP`), not a tool crash. Marking it as `isError: True` tricks Claude into treating a successful lookup as a failure and triggers needless retries.
3. **Dumping `45 KB` of raw JavaScript Object Notation (`JSON`) or unsearched large tool catalogs into context:** Shape tool responses down to the minimal actionable fields the model actually needs. In addition, enable **`tool_search`** once a catalog reaches **`>= 10` tools or `10,000` tokens** (tool selection accuracy drops sharply past **`30–50` tools**) so unused schemas stay out of the prompt-cache prefix.

---

## 2. Core Terminology & Study-Guide Anchor

- **Authoritative References:** Read the [D8 Tools & MCP Study Guide](../Domain-Study-Guides/D8-Tools-and-MCP.md) for the complete Built-in versus Custom versus Skill versus `MCP` decision matrix, `strict: true` (`additionalProperties: false`) schema rules, `isError` (`MCP`) versus `is_error` (Messages API) details, and `OAuth 2.1` with `Origin` security requirements. You can also consult [Quick-Reference.md](../Cheat-Sheets/Quick-Reference.md) for a concise summary of `mcp>=2.0.0` import updates.
- **Related Scenarios:** Review `S22` in [`Scenarios.md`](./Scenarios.md) for a focused single-domain drill on this topic.

---

## 3. How the System Works (Capability & Transport Flow)

```mermaid
---
config:
  fontFamily: "Arial, sans-serif"
  flowchart:
    padding: 16
---
flowchart TD
    Need["New Capability Needed"] --> Q1{"Procedural playbook\nwith no live API?"}
    Q1 -->|"Yes"| Skill["SKILL.md\n(Procedural Playbook)"]
    Q1 -->|"No (Live I/O)"| Q2{"Shared across multiple\nClaude apps / teams?"}
    Q2 -->|"No (Single local app)"| Custom["Custom Tool\n(in-process function)"]
    Q2 -->|"Yes"| MCP["MCPServer\n(mcp.server.MCPServer)"]
    MCP --> Trans{"Local CLI subprocess\nor shared remote service?"}
    Trans -->|"Local machine"| Stdio["stdio Transport"]
    Trans -->|"Shared remote HTTP"| HTTP["Streamable HTTP\n(streamable_http_client +\nOAuth 2.1 + Origin check)"]
```

1. **Pick the right capability and transport (`D8.2`, `D8.3`):** Start by matching the problem to the simplest option that fits. Use `SKILL.md` for portable procedural checklists that require no live external Input/Output (`I/O`), use a custom in-process tool when only a single local application needs the logic, and deploy an `MCPServer` when multiple Claude applications must share one live backend. For local Command-Line Interface (`CLI`) subprocesses, run the server over `stdio`. For shared remote services, run Streamable HTTP protected by `OAuth 2.1` authentication and `Origin` header validation. Picking the wrong layer causes common exam traps: wrapping static instructions in a server wastes maintenance effort, while running per-app `stdio` subprocesses duplicates backend logic and breaks centralized access control.

2. **Eliminate schema confusion and shape tool outputs (`D8.1`):** Write tool descriptions that show the exact expected format with concrete examples, such as `'SKU-1234'` for a Stock Keeping Unit (`SKU`), and return structured recovery errors whenever Claude passes the wrong format. Trim bloated `45-KB` database rows down to only the actionable fields the next reasoning step needs, and return `isError: False` when a valid query simply finds zero matching rows. Once a tool catalog grows to **`>= 10` tools or `10,000` tokens**, enable `tool_search` because tool-selection accuracy drops sharply past **`30–50` tools**. Skipping these steps floods the context window with noise, drives up input token costs, and traps the agent in retry loops over valid empty results.

3. **Connect remotely without custom glue code (`D8.2`):** When calling a remote `MCPServer` from the Messages API, use the native **MCP Connector** (`mcp_servers` and `mcp_toolset`) instead of hand-coding HTTP transport plumbing inside your application loop. On `mcp>=2.0.0`, adopt **stateless Streamable HTTP (`2026-07-28`)** so your server can scale cleanly behind horizontal load balancers without pinning clients to one worker's memory. Building ad-hoc wrapper code or assuming stateful single-process sessions creates brittle deployments that fail under concurrent traffic and miss built-in platform support.

---

## 4. Usage Flow 1: `MCPServer` v2 With Response Shaping & Recovery Errors (`D8.1`, `D8.2`)

**Scenario Delta:** A web desk, a Slack bot, and Claude Code share live inventory lookups. Replace legacy `FastMCP` with `MCPServer`, guide Claude away from passing product names by returning a structured recovery error, and shape `45-KB` warehouse records down to three fields. Remote clients connect using `from mcp.client.streamable_http import streamable_http_client`.

```python
import json
import re
from mcp.server import MCPServer
from mcp.types import CallToolResult, TextContent

mcp = MCPServer("inventory")
SKU_PATTERN = re.compile(r"^SKU-\d{4,}$")


@mcp.tool()
def check_stock(sku_id: str) -> CallToolResult:
    """Look up live stock using exact SKU format, e.g. 'SKU-1234'. Never pass a product name."""
    if not SKU_PATTERN.match(sku_id):
        payload = {
            "error": "invalid_sku_format",
            "received": sku_id,
            "hint": "Pass an exact SKU matching 'SKU-<digits>' (for example, 'SKU-1234').",
        }
        return CallToolResult(isError=True, content=[TextContent(type="text", text=json.dumps(payload))])
    payload = {"sku_id": sku_id, "available_qty": 42, "warehouse_code": "US-EAST-2"}
    return CallToolResult(isError=False, content=[TextContent(type="text", text=json.dumps(payload))])
```

**Step-by-step code walkthrough:**
- `from mcp.server import MCPServer` and `mcp = MCPServer("inventory")`: Imports and creates the `mcp>=2.0.0` server class. This avoids the legacy `mcp 1.x` `FastMCP` import error that frequently appears as an exam distractor.
- `SKU_PATTERN = re.compile(r"^SKU-\d{4,}$")`: Compiles a strict regular expression to validate the identifier format in Python before touching the backend. Catching malformed inputs early prevents wasted database or Representational State Transfer (`REST`) API calls.
- `@mcp.tool()` and the function docstring: Registers `check_stock` as an `MCP` tool and exposes a clear description to Claude. Including a concrete example (`'SKU-1234'`) and a negative rule ("Never pass a product name") prevents ambiguous parameter guesses without bloating the catalog with duplicate tools.
- `if not SKU_PATTERN.match(sku_id): ... return CallToolResult(isError=True, ...)`: Rejects invalid formats with a structured JSON recovery error containing `error`, `received`, and `hint`. Returning an actionable hint tells Claude how to self-correct on the next turn instead of receiving a cryptic `"error"` string that causes blind retries.
- `payload = {"sku_id": sku_id, "available_qty": 42, "warehouse_code": "US-EAST-2"}` and `return CallToolResult(isError=False, ...)`: Shapes the output down from `45 KB` of raw warehouse columns to three fields that answer the inventory question. It also uses camelCase `isError=False` to mark a normal, successful tool execution.

Remember to return `isError: false` in `MCP` `CallToolResult` objects for valid empty search results (such as `{"count": 0, "matches": []}`), because zero matches is not a tool failure. By contrast, `is_error` (in snake_case) belongs only in Messages API `tool_result` blocks. See the [D8 Study Guide](../Domain-Study-Guides/D8-Tools-and-MCP.md) for the complete `streamable_http_client` and `tool_search` setup.

---

## 5. Practice Questions (Try Before Peeking!)

### Q1. Shared Inventory REST API Across 3 Claude Apps
A web desk, a Slack bot, and Claude Code all need live access to an internal inventory REST API. Currently Claude passes product names into `check_stock(sku_id)`, receives `"error"`, and raw calls return `45-KB` `JSON` rows. What is the right architecture on `mcp==2.3.0`?

- **A)** Deploy a local `stdio` `FastMCP` subprocess inside each app and return all `45-KB` fields.
- **B)** Build a shared **`MCPServer`** over Streamable HTTP (`streamable_http_client`, `OAuth 2.1` + `Origin` check), clarify `sku_id` with `'SKU-1234'` example + recovery error, and shape responses to `{"sku_id", "available_qty", "warehouse_code"}`.
- **C)** Write a `SKILL.md` file explaining how to curl the REST API.
- **D)** Add `check_stock_by_name` and set `isError: True` whenever stock is `0`.

<details>
<summary>Show Answer & Explanation</summary>

- **Domain & Main Topic:** `D8.1`–`D8.3` (Tool Design, `MCPServer` v2, and Capability Selection)
- **Why Correct (`B`):** When three separate Claude applications need live access to the same external backend, the right design is one shared `MCPServer` exposed over Streamable HTTP and secured with `OAuth 2.1` authentication and `Origin` header validation, with remote clients using `streamable_http_client` on `mcp==2.3.0`. Clarifying `sku_id` with a concrete `'SKU-1234'` example and returning a structured recovery error teaches Claude to fix bad inputs without adding extra tools, while shaping the JSON output down to three fields removes `45 KB` of unnecessary context noise.
- **Why Other Options Are Incorrect:**
  - **A is wrong:** This option looks tempting if you copied an older tutorial, but `FastMCP` is a deprecated `mcp 1.x` name that does not match `mcp==2.3.0`. In addition, `stdio` is meant for local single-machine subprocesses rather than a shared service across three apps, and returning full `45-KB` payloads floods the context window.
  - **C is wrong:** A `SKILL.md` file is a good choice for a repeatable procedural checklist, which makes it sound lightweight and easy to share. However, it cannot serve as an authenticated, live REST API integration, and telling the model how to run `curl` pushes transport and security responsibility onto ad-hoc prompt instructions.
  - **D is wrong:** Adding `check_stock_by_name` tries to work around a poor tool description by growing the tool catalog, which increases tool-selection confusion and maintenance cost. Worse, marking `0` stock with `isError: True` confuses a valid business answer with a tool crash and triggers unnecessary retry loops.
- **When to Pick Which (Exam Hint):** Pick **`MCPServer` over Streamable HTTP with `OAuth 2.1` and `Origin` validation** whenever multiple applications share a live remote API. Pick **`stdio`** for a local single-machine CLI subprocess, and pick **`SKILL.md`** for a procedural playbook with no live backend server.

</details>

---

### Q2. Scaling Beyond `10+` Tools (`10,000` Tokens) & `ToolAnnotations` Trust
An agent connects to an `MCPServer` exposing `55` enterprise tools, causing high input token costs and slow prompt-cache warmups. Meanwhile, a developer relies on `readOnlyHint=True` in third-party `ToolAnnotations` to skip `PreToolUse` approval. What two fixes are needed?

- **A)** Enable **`tool_search`** (`_regex` or `_bm25`) to load tools on demand, and enforce real approval gates in **`PreToolUse` / server auth** rather than trusting `ToolAnnotations`.
- **B)** Inline all `55` full schemas into `CLAUDE.md` and trust `readOnlyHint=True`.
- **C)** Switch `isError` to `is_error` on the `MCPServer`.
- **D)** Disable prompt caching whenever more than 10 tools exist.

<details>
<summary>Show Answer & Explanation</summary>

- **Domain & Main Topic:** `D8.1` (Tool Discovery and `MCP` Security)
- **Why Correct (`A`):** With `55` tools, the catalog is far above the `>= 10` tools or `10,000` tokens threshold where `tool_search` (`_regex` or `_bm25`) should be enabled, and well past the `30–50` tool range where selection accuracy degrades sharply. Loading tool definitions on demand keeps unused schemas out of the static prompt-cache prefix. For security, `ToolAnnotations` such as `readOnlyHint=True` are only advisory hints from the server, so real approval enforcement must live in your `PreToolUse` hook and server-side authorization.
- **Why Other Options Are Incorrect:**
  - **B is wrong:** Putting all `55` schemas directly into `CLAUDE.md` moves the token bloat into the instructions instead of removing it, so costs and latency stay high. Trusting `readOnlyHint=True` from a third-party server creates a security gap because an untrusted or misconfigured server can advertise a destructive tool as read-only.
  - **C is wrong:** Switching `isError` to `is_error` confuses two different protocol layers and does nothing to reduce tool-catalog size or enforce approvals. `MCP` uses camelCase `isError` in `CallToolResult`, whereas snake_case `is_error` belongs only in Messages API `tool_result` blocks.
  - **D is wrong:** Disabling prompt caching when a catalog exceeds 10 tools throws away the exact cost and latency savings that caching provides for repeated prefixes. The right fix is keeping the catalog prefix small with `tool_search`, not turning caching off.
- **When to Pick Which (Exam Hint):** Whenever an exam prompt mentions a large tool catalog reaching **`>= 10` tools or `10,000` tokens** (and especially **`30–50` tools** or more), choose **`tool_search`**. Whenever a prompt asks whether to gate approvals on **`ToolAnnotations`**, remember that annotations are untrusted User Interface (`UI`) hints and enforce policy in **`PreToolUse` or server auth**.

</details>

---

## 6. Self-Check & Exam-Day Memory Hook

Use these quick checks to verify you can spot every `D8.1`–`D8.3` exam trap under time pressure:

- **Use `SKILL.md` for portable procedural recipes:** Choose a skill when the agent only needs instructions and no live API, which prevents unnecessarily building and maintaining a server.
- **Use custom in-process tools for single-app logic:** Keep simple, app-specific functions inside the application itself instead of over-engineering a standalone remote server.
- **Use `MCPServer` (`mcp>=2.0.0`) for shared external `I/O`:** Deploy stateless Streamable HTTP (`2026-07-28`) with `streamable_http_client`, `OAuth 2.1`, and `Origin` validation—or use the native Messages API `mcp_servers` and `mcp_toolset` connector—to avoid duplicated wrappers, legacy `mcp 1.x` imports (`FastMCP`, `streamablehttp_client`), and unauthenticated remote endpoints.
- **Shape tool responses to minimal actionable fields:** Return only the few fields Claude needs for the next decision so raw `45-KB` records do not flood the context window.
- **Keep `isError` and `is_error` distinct and respect empty results:** Return `CallToolResult(isError=False)` in `MCP` for valid empty search results to prevent needless retry loops, and reserve snake_case `is_error` for Messages API `tool_result` blocks.
- **Never treat `ToolAnnotations` as a security boundary:** Values such as `readOnlyHint=True` are untrusted hints that a third-party server could spoof, so enforce real approval gates in `PreToolUse` hooks and server-side authorization.
- **Turn on `tool_search` before tool catalogs grow out of control:** Enable `tool_search` once a catalog reaches `>= 10` tools or `10,000` tokens (and before passing `30–50` tools) so unused schemas stay out of the prompt-cache prefix and selection accuracy stays high.
