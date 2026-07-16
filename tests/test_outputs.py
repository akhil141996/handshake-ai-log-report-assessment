import json
import re
from collections import Counter
from pathlib import Path

REPORT = Path("/app/report.json")
LOG = Path("/app/access.log")

def _expected():
    """Derive ground truth from the access log using the same rules as the task."""
    paths, ips, total = Counter(), set(), 0
    with open(LOG) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            total += 1
            ips.add(line.split()[0])
            m = re.search(r'"(?:GET|POST|PUT|DELETE|HEAD|PATCH) (\S+) ', line)
            if m:
                paths[m.group(1)] += 1
    return {
        "total_requests": total,
        "unique_ips": len(ips),
        "top_path": paths.most_common(1)[0][0],
    }


def test_report_has_exactly_three_keys():
    """Criterion: report contains exactly three keys — total_requests, unique_ips, top_path."""
    data = json.loads(REPORT.read_text())
    assert set(data.keys()) == {"total_requests", "unique_ips", "top_path"}, (
        f"expected exactly {{total_requests, unique_ips, top_path}}, got {set(data.keys())}"
    )


def test_total_requests():
    """Criterion: total_requests — integer count of requests."""
    data = json.loads(REPORT.read_text())
    expected = _expected()["total_requests"]
    assert isinstance(data["total_requests"], int), "total_requests must be an integer"
    assert data["total_requests"] == expected, (
        f"total_requests: got {data['total_requests']}, expected {expected}"
    )


def test_unique_ips():
    """Criterion: unique_ips — integer count of distinct client IP addresses."""
    data = json.loads(REPORT.read_text())
    expected = _expected()["unique_ips"]
    assert isinstance(data["unique_ips"], int), "unique_ips must be an integer"
    assert data["unique_ips"] == expected, (
        f"unique_ips: got {data['unique_ips']}, expected {expected}"
    )


def test_top_path():
    """Criterion: top_path — string, request path with the highest number of hits."""
    data = json.loads(REPORT.read_text())
    expected = _expected()["top_path"]
    assert isinstance(data["top_path"], str), "top_path must be a string"
    assert data["top_path"] == expected, (
        f"top_path: got {data['top_path']!r}, expected {expected!r}"
    )
