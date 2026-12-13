"""One pipeline for CLI, local HTTP automation and optional n8n scheduling."""

import argparse
import hashlib
import json
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from time import perf_counter
from uuid import uuid4

from insightflow.analytics import analyze
from insightflow.insights import insights
from insightflow.pipeline import clean_data, read_upload
from insightflow.reports import excel_report, pdf_report


def run_pipeline(dataset, output="runtime", currency="ILS", source=None):
    started = perf_counter()
    timestamp = datetime.now(timezone.utc).isoformat()
    root = Path(output)
    root.mkdir(parents=True, exist_ok=True)
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S") + "-" + uuid4().hex[:8]
    folder = root / run_id
    folder.mkdir()
    entry = {
        "run_id": run_id,
        "started_at": timestamp,
        "dataset": Path(dataset).name,
        "currency": currency,
        "source": source or Path(dataset).name,
    }
    try:
        content = Path(dataset).read_bytes()
        entry["sha256"] = hashlib.sha256(content).hexdigest()
        (folder / ("original" + Path(dataset).suffix)).write_bytes(content)
        result = clean_data(read_upload(content, Path(dataset).name))
        if result.clean.empty:
            raise ValueError("No accepted rows remain after validation.")
        a = analyze(result.clean)
        result.clean.to_csv(folder / "cleaned.csv", index=False)
        result.quarantine.to_csv(folder / "quarantine.csv", index=False)
        result.findings.to_csv(folder / "quality_findings.csv", index=False)
        (folder / "management.xlsx").write_bytes(excel_report(result, a, currency, entry["source"]))
        (folder / "management.pdf").write_bytes(pdf_report(result, a, currency, entry["source"]))
        (folder / "insights.json").write_text(json.dumps(insights(a), indent=2))
        entry.update(status="success", quality=result.summary, kpis=a["kpis"], output=str(folder))
    except Exception as exc:
        entry.update(status="error", error=f"{type(exc).__name__}: {exc}")
        raise
    finally:
        entry["finished_at"] = datetime.now(timezone.utc).isoformat()
        entry["duration_seconds"] = round(perf_counter() - started, 4)
        (folder / "execution.json").write_text(json.dumps(entry, indent=2))
        with (root / "history.jsonl").open("a") as log:
            log.write(json.dumps(entry) + "\n")
    return entry


def serve(data_dir, output, port):
    directory = Path(data_dir).resolve()

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            if self.path != "/run":
                self.send_error(404)
                return
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if not 0 < length < 2048:
                    raise ValueError("Small JSON payload required")
                payload = json.loads(self.rfile.read(length))
                name = payload["dataset"]
                path = (directory / name).resolve()
                if path.parent != directory or path.suffix not in [".csv", ".xlsx"]:
                    raise ValueError("Dataset must be a file in the configured input directory")
                entry = run_pipeline(path, output, payload.get("currency", "ILS"))
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps(entry).encode())
            except Exception as exc:
                self.send_response(400)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"error": str(exc)}).encode())

    HTTPServer(("127.0.0.1", port), Handler).serve_forever()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    run = sub.add_parser("run")
    run.add_argument("dataset")
    run.add_argument("--output", default="runtime")
    run.add_argument("--currency", default="ILS")
    run.add_argument("--source")
    server = sub.add_parser("serve")
    server.add_argument("--data-dir", default="data/synthetic")
    server.add_argument("--output", default="runtime")
    server.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    if args.command == "serve":
        serve(args.data_dir, args.output, args.port)
    else:
        print(
            json.dumps(
                run_pipeline(args.dataset, args.output, args.currency, args.source), indent=2
            )
        )


if __name__ == "__main__":
    main()
