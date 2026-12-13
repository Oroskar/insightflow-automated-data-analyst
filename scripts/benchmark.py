"""Measure cleaning + all analytics; excludes data generation and file I/O."""

import json
import platform
import statistics
from pathlib import Path
from time import perf_counter

from insightflow.analytics import analyze
from insightflow.data import synthetic
from insightflow.pipeline import clean_data


def main():
    rows = []
    source = synthetic(26000)
    for size in [1000, 10000, 50000]:
        raw = source.head(size)
        timings = []
        for _ in range(3):
            start = perf_counter()
            result = clean_data(raw)
            a = analyze(result.clean)
            timings.append(round(perf_counter() - start, 4))
        rows.append(
            {
                "rows": len(raw),
                "trials_seconds": timings,
                "median_seconds": statistics.median(timings),
                "accepted_rows": len(result.clean),
                "revenue": a["kpis"]["revenue"],
            }
        )
    Path("docs/benchmarks.json").write_text(
        json.dumps(
            {
                "platform": platform.platform(),
                "python": platform.python_version(),
                "scope": "clean_data + all dashboard analytics queries; no generation, I/O or reports",
                "repetitions": 3,
                "results": rows,
            },
            indent=2,
        )
    )
    print(json.dumps(rows, indent=2))


if __name__ == "__main__":
    main()
