#!/usr/bin/env python3
"""Repeatable local CDP timing harness for cloak-use page reads/navigation."""
import json
import os
import statistics
import time
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cloak

URL = os.environ.get("CLOAK_BENCH_URL", "http://127.0.0.1:8765/fixture.html")
WARMUPS = max(0, int(os.environ.get("BENCH_WARMUPS", "3")))
ITERATIONS = max(1, int(os.environ.get("BENCH_ITERATIONS", "20")))


def measure(label, operation):
    for _ in range(WARMUPS):
        operation()
    samples = []
    chars = 0
    for _ in range(ITERATIONS):
        start = time.perf_counter()
        result = operation()
        samples.append((time.perf_counter() - start) * 1000)
        if isinstance(result, dict):
            chars = max(chars, len(json.dumps(result, ensure_ascii=False)))
    ordered = sorted(samples)
    p95 = ordered[min(len(ordered) - 1, int(0.95 * len(ordered)))]
    return {
        "operation": label,
        "samples": len(samples),
        "median_ms": round(statistics.median(samples), 3),
        "p95_ms": round(p95, 3),
        "max_result_json_chars": chars,
    }


def main():
    cloak.attach(new_url=URL)
    results = [
        measure("read_page_interactive", lambda: cloak.read_page(include="interactive", max_nodes=1500)),
        measure("read_page_all", lambda: cloak.read_page(include="all", max_nodes=1500)),
        measure("goto_fast_interactive", lambda: cloak.goto_fast(URL, include="interactive", max_nodes=1500)),
        measure("goto_then_read_interactive", lambda: (cloak.goto(URL), cloak.read_page(include="interactive", max_nodes=1500))),
    ]
    print(json.dumps({"url": URL, "warmups": WARMUPS, "iterations": ITERATIONS, "results": results}, indent=2))


if __name__ == "__main__":
    main()
