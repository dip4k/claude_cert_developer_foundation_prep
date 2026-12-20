# Scenario Format Template (`CCDV-F`)

Use this format when adding new scenarios to `Scenario-Bank/Scenarios.md`.

---

## `SXX` — `<Descriptive Scenario Title>` (`DX.Y`, `<Secondary Skill IDs>`)

### Context & Constraints
Describe the real-world system, traffic or volume, latency/cost/compliance constraints, and what is currently failing or being designed.

### Key Decision / Binding Constraint
Identify the single constraint that narrows the valid design space (for example: deterministic audit trail, cloud residency, strict output schema, or prompt-injection boundary).

### Recommended Solution
Explain the recommended architecture or workflow in plain, full sentences, including a short Python 3.12+ snippet or configuration example when helpful.

### Trade-Offs & Rejected Alternatives
- **Rejected Approach 1:** Explain why it looks tempting and what concrete failure mode makes it wrong here.
- **Rejected Approach 2:** Explain the trade-off or hidden cost it introduces.

### Follow-Up Twister
Pose a single constraint change (for example, corpus grows 10x or a tool becomes irreversible) and state briefly how the design adapts.
