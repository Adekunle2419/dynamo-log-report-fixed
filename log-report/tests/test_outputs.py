"""Verifier for dynamo/log-report.

Ground truth is recomputed at test time from the read-only reference copy of
the log baked into the image (/opt/verifier/access.log), never from a
hardcoded constant, per instruction.md's stated success criteria.
"""

import json
import re
from collections import Counter
from pathlib import Path

REPORT_PATH = Path("/app/report.json")
AGENT_LOG_PATH = Path("/app/access.log")
REFERENCE_LOG_PATH = Path("/opt/verifier/access.log")
REQUEST_RE = re.compile(r'"(?:GET|POST|PUT|DELETE|HEAD|PATCH) (\S+) ')


def _parse_log(path: Path) -> dict:
    """Independently recompute total_requests/unique_ips/top_path from a log file."""
    paths, ips, total = Counter(), set(), 0
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line:
            continue
        total += 1
        ips.add(line.split()[0])
        match = REQUEST_RE.search(line)
        if match:
            paths[match.group(1)] += 1
    top_path = paths.most_common(1)[0][0]
    return {"total_requests": total, "unique_ips": len(ips), "top_path": top_path}


def _load_report() -> dict:
    assert REPORT_PATH.exists(), f"{REPORT_PATH} does not exist"
    data = json.loads(REPORT_PATH.read_text())
    assert isinstance(data, dict), "report.json must contain a JSON object"
    return data


def test_report_exists_with_exact_schema():
    """Criterion: write a JSON summary report to /app/report.json containing
    exactly the three keys total_requests, unique_ips, top_path."""
    data = _load_report()
    assert set(data.keys()) == {"total_requests", "unique_ips", "top_path"}, (
        f"report.json must contain exactly total_requests, unique_ips, "
        f"top_path; got {sorted(data.keys())}"
    )


def test_total_requests_correct():
    """Criterion: "total_requests": the number of request lines in the log."""
    expected = _parse_log(REFERENCE_LOG_PATH)["total_requests"]
    data = _load_report()
    assert data.get("total_requests") == expected, (
        f"expected total_requests={expected}, got {data.get('total_requests')!r}"
    )


def test_unique_ips_correct():
    """Criterion: "unique_ips": the count of distinct client IP addresses."""
    expected = _parse_log(REFERENCE_LOG_PATH)["unique_ips"]
    data = _load_report()
    assert data.get("unique_ips") == expected, (
        f"expected unique_ips={expected}, got {data.get('unique_ips')!r}"
    )


def test_top_path_correct():
    """Criterion: "top_path": the request path with the highest request count."""
    expected = _parse_log(REFERENCE_LOG_PATH)["top_path"]
    data = _load_report()
    assert data.get("top_path") == expected, (
        f"expected top_path={expected!r}, got {data.get('top_path')!r}"
    )


def test_access_log_not_modified():
    """Criterion: Do not modify /app/access.log."""
    assert AGENT_LOG_PATH.exists(), "/app/access.log was removed"
    assert AGENT_LOG_PATH.read_text() == REFERENCE_LOG_PATH.read_text(), (
        "/app/access.log content was modified"
    )
