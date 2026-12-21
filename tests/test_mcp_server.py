from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from qa_mcp.server import handle_jsonrpc_request  # noqa: E402


class McpServerTests(unittest.TestCase):
    def test_initialize_and_list_tools(self) -> None:
        init_res = handle_jsonrpc_request({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
        self.assertEqual(init_res["result"]["serverInfo"]["name"], "qa-mcp-server")

        list_res = handle_jsonrpc_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
        tools = list_res["result"]["tools"]
        names = {tool["name"] for tool in tools}
        self.assertEqual(
            names,
            {"generate_pairwise_cases", "audit_test_flakiness", "check_requirement_coverage"},
        )
        for tool in tools:
            self.assertEqual(
                tool.get("annotations"),
                {
                    "readOnlyHint": True,
                    "destructiveHint": False,
                    "idempotentHint": True,
                    "openWorldHint": False,
                },
            )

    def test_call_pairwise_generator_tool(self) -> None:
        res = handle_jsonrpc_request(
            {
                "jsonrpc": "2.0",
                "id": 3,
                "method": "tools/call",
                "params": {
                    "name": "generate_pairwise_cases",
                    "arguments": {
                        "parameters": {
                            "rail": ["FEDWIRE", "SWIFT", "ACH"],
                            "currency": ["USD", "EUR", "GBP"],
                            "tier": ["STANDARD", "PRIORITY"],
                        }
                    },
                },
            }
        )
        data = res["result"]["structuredContent"]
        self.assertEqual(data["total_cartesian"], 18)
        self.assertLess(data["pairwise_count"], 18)
        self.assertGreater(data["reduction_pct"], 40.0)

    def test_call_flakiness_and_coverage_tools(self) -> None:
        flaky_res = handle_jsonrpc_request(
            {
                "jsonrpc": "2.0",
                "id": 4,
                "method": "tools/call",
                "params": {
                    "name": "audit_test_flakiness",
                    "arguments": {"report_path": str(ROOT / "sample_data" / "sample_run.json")},
                },
            }
        )
        flaky_data = flaky_res["result"]["structuredContent"]
        self.assertEqual(flaky_data["flaky_count"], 1)
        self.assertEqual(flaky_data["hard_failure_count"], 0)

        cov_res = handle_jsonrpc_request(
            {
                "jsonrpc": "2.0",
                "id": 5,
                "method": "tools/call",
                "params": {
                    "name": "check_requirement_coverage",
                    "arguments": {
                        "requirements": ["REQ-01", "REQ-02", "REQ-03"],
                        "test_paths": [str(ROOT / "sample_data" / "sample.feature")],
                    },
                },
            }
        )
        cov_data = cov_res["result"]["structuredContent"]
        self.assertEqual(cov_data["covered"], ["REQ-01", "REQ-02"])
        self.assertEqual(cov_data["uncovered"], ["REQ-03"])

    def test_unknown_tool_returns_jsonrpc_error(self) -> None:
        res = handle_jsonrpc_request(
            {
                "jsonrpc": "2.0",
                "id": 6,
                "method": "tools/call",
                "params": {"name": "nonexistent_tool", "arguments": {}},
            }
        )
        self.assertEqual(res["error"]["code"], -32601)


if __name__ == "__main__":
    unittest.main()
