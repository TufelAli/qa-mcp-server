# QA MCP Server (Model Context Protocol for SDET Workflows)

A zero-dependency Python **Model Context Protocol (MCP)** stdio server exposing SDET engineering tools to **Claude, Cursor, and GitHub Copilot**.

## Exposed MCP Tools

| Tool | Behavioral Annotations | Description |
|---|---|---|
| `generate_pairwise_cases` | `readOnly`, `idempotent`, non-destructive, closed-world | Generates minimal 2-wise combinatorial matrices for workflow parameters |
| `audit_test_flakiness` | `readOnly`, `idempotent`, non-destructive, closed-world | Parses Playwright JSON reports to separate retried flaky tests from hard failures |
| `check_requirement_coverage` | `readOnly`, `idempotent`, non-destructive, closed-world | Maps acceptance criteria IDs (`REQ-XX`) against `.feature` and test files |

## Privacy & Security Model
- Runs locally over **stdio** with zero outbound network requests (`openWorldHint: false`) and zero telemetry.
- All exposed tools are **read-only** and **non-destructive** (`readOnlyHint: true`, `destructiveHint: false`, `idempotentHint: true`), reading only explicit local report or test spec paths provided in tool arguments.

## Client Configuration (`examples/mcp_client_config.json`)

```json
{
  "mcpServers": {
    "qa-mcp-server": {
      "command": "python",
      "args": ["-m", "qa_mcp"],
      "env": { "PYTHONPATH": "src" }
    }
  }
}
```

## Quick Start

```bash
# Run MCP JSON-RPC & tool tests
python -m unittest discover -s tests -v

# Start the stdio MCP server
PYTHONPATH=src python -m qa_mcp
```
