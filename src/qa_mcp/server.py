from __future__ import annotations

import json
import sys
from typing import Any, Callable

from qa_mcp.tools import audit_test_flakiness, check_requirement_coverage, generate_pairwise_cases

TOOL_DEFINITIONS = [
    {
        "name": "generate_pairwise_cases",
        "description": "Generate minimal 2-wise combinatorial test cases for configurable financial workflows.",
        "annotations": {
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": False,
        },
        "inputSchema": {
            "type": "object",
            "properties": {
                "parameters": {
                    "type": "object",
                    "additionalProperties": {"type": "array", "items": {"type": "string"}},
                }
            },
            "required": ["parameters"],
        },
    },
    {
        "name": "audit_test_flakiness",
        "description": "Scan a Playwright-style JSON report and summarize retried flaky tests vs hard failures.",
        "annotations": {
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": False,
        },
        "inputSchema": {
            "type": "object",
            "properties": {"report_path": {"type": "string"}},
            "required": ["report_path"],
        },
    },
    {
        "name": "check_requirement_coverage",
        "description": "Verify requirement IDs (e.g., REQ-01) are covered by Gherkin feature or test spec files.",
        "annotations": {
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": False,
        },
        "inputSchema": {
            "type": "object",
            "properties": {
                "requirements": {"type": "array", "items": {"type": "string"}},
                "test_paths": {"type": "array", "items": {"type": "string"}},
            },
            "required": ["requirements", "test_paths"],
        },
    },
]

_HANDLERS: dict[str, Callable[..., dict]] = {
    "generate_pairwise_cases": lambda args: generate_pairwise_cases(args["parameters"]),
    "audit_test_flakiness": lambda args: audit_test_flakiness(args["report_path"]),
    "check_requirement_coverage": lambda args: check_requirement_coverage(
        args["requirements"], args["test_paths"]
    ),
}


def handle_jsonrpc_request(request: dict[str, Any]) -> dict[str, Any] | None:
    req_id = request.get("id")
    method = request.get("method", "")
    params = request.get("params") or {}

    if method == "notifications/initialized":
        return None

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "serverInfo": {"name": "qa-mcp-server", "version": "1.0.0"},
                "capabilities": {"tools": {}},
            },
        }

    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOL_DEFINITIONS}}

    if method == "tools/call":
        name = params.get("name")
        arguments = params.get("arguments") or {}
        if name not in _HANDLERS:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32601, "message": f"Unknown tool: {name}"},
            }
        try:
            output = _HANDLERS[name](arguments)
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(output, indent=2)}],
                    "structuredContent": output,
                },
            }
        except (KeyError, FileNotFoundError, ValueError) as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32602, "message": str(exc)},
            }

    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Unsupported method: {method}"},
    }


def serve_stdio() -> None:
    for line in sys.stdin:
        raw = line.strip()
        if not raw:
            continue
        response = handle_jsonrpc_request(json.loads(raw))
        if response is not None:
            sys.stdout.write(json.dumps(response) + "\n")
            sys.stdout.flush()
