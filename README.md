# QA MCP Server (Model Context Protocol for SDET Workflows)

A zero-dependency Python **Model Context Protocol (MCP)** stdio server exposing SDET engineering tools to **Claude, Cursor, and GitHub Copilot**.

## Exposed MCP Tools

| Tool | Description |
|---|---|
| `generate_pairwise_cases` | Generates minimal 2-wise combinatorial matrices for workflow parameters |
| `audit_test_flakiness` | Parses Playwright JSON reports to separate retried flaky tests from hard failures |
| `check_requirement_coverage` | Maps acceptance criteria IDs (`REQ-XX`) against `.feature` and test files |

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
