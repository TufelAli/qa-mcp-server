from __future__ import annotations

import itertools
import json
import re
from pathlib import Path


def generate_pairwise_cases(parameters: dict[str, list[str]]) -> dict:
    """Greedy 2-wise combinatorial test generator returning minimal rows covering all pairs."""
    keys = list(parameters.keys())
    if len(keys) < 2:
        cases = [{keys[0]: v} for v in parameters[keys[0]]] if keys else []
        return {"total_cartesian": len(cases), "pairwise_count": len(cases), "cases": cases}

    all_pairs: set[tuple[tuple[str, str], tuple[str, str]]] = set()
    for i in range(len(keys)):
        for j in range(i + 1, len(keys)):
            k1, k2 = keys[i], keys[j]
            for v1 in parameters[k1]:
                for v2 in parameters[k2]:
                    all_pairs.add(((k1, str(v1)), (k2, str(v2))))

    cartesian_pool = [
        dict(zip(keys, combo))
        for combo in itertools.product(*(parameters[k] for k in keys))
    ]

    selected: list[dict[str, str]] = []
    uncovered = set(all_pairs)
    while uncovered:
        best_case = None
        best_covered: set = set()
        for candidate in cartesian_pool:
            covered = {
                ((keys[i], str(candidate[keys[i]])), (keys[j], str(candidate[keys[j]])))
                for i in range(len(keys))
                for j in range(i + 1, len(keys))
            } & uncovered
            if len(covered) > len(best_covered):
                best_covered = covered
                best_case = candidate
        if not best_case or not best_covered:
            break
        selected.append({k: str(v) for k, v in best_case.items()})
        uncovered -= best_covered

    return {
        "total_cartesian": len(cartesian_pool),
        "pairwise_count": len(selected),
        "reduction_pct": round(((len(cartesian_pool) - len(selected)) / len(cartesian_pool)) * 100, 1)
        if cartesian_pool
        else 0.0,
        "cases": selected,
    }


def audit_test_flakiness(report_path: str) -> dict:
    """Scan a Playwright-style JSON report for retried flaky tests and failures."""
    payload = json.loads(Path(report_path).read_text(encoding="utf-8"))
    flaky_tests: list[dict] = []
    hard_failures: list[str] = []
    total_specs = 0

    def walk(suite: dict) -> None:
        nonlocal total_specs
        for spec in suite.get("specs", []):
            total_specs += 1
            title = spec.get("title", "unnamed")
            for test in spec.get("tests", []):
                results = test.get("results", [])
                if not results:
                    continue
                final_status = results[-1].get("status", "failed")
                if len(results) > 1 and final_status == "passed":
                    flaky_tests.append({"title": title, "retries": len(results) - 1})
                elif final_status != "passed":
                    hard_failures.append(title)
        for child in suite.get("suites", []):
            walk(child)

    for s in payload.get("suites", []):
        walk(s)

    return {
        "total_specs": total_specs,
        "flaky_count": len(flaky_tests),
        "hard_failure_count": len(hard_failures),
        "flaky_tests": flaky_tests,
        "hard_failures": hard_failures,
    }


def check_requirement_coverage(requirements: list[str], test_paths: list[str]) -> dict:
    """Verify each requirement ID (e.g. REQ-01) is tagged in at least one test/feature file."""
    corpus = "\n".join(Path(p).read_text(encoding="utf-8") for p in test_paths)
    covered: list[str] = []
    uncovered: list[str] = []
    for req in requirements:
        if re.search(rf"(?:@|\[|\b){re.escape(req)}(?:\]|\b)", corpus):
            covered.append(req)
        else:
            uncovered.append(req)

    total = len(requirements)
    return {
        "total_requirements": total,
        "covered_count": len(covered),
        "coverage_pct": round((len(covered) / total) * 100.0, 1) if total else 100.0,
        "covered": covered,
        "uncovered": uncovered,
    }
