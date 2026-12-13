# Local reporting automation

The same Python pipeline powers the dashboard and this workflow. No n8n paid features, cloud account or API keys are required. The Python service binds to **127.0.0.1** and accepts file basenames only inside its configured input directory. It is a trusted-local demonstration, not an Internet service.

```bash
# Terminal 1, from the repository root
source .venv/bin/activate
python -m insightflow.cli serve --data-dir data/synthetic --output runtime

# Terminal 2: use an isolated profile, preserving any existing n8n configuration
N8N_USER_FOLDER="$PWD/runtime/n8n-profile" N8N_DIAGNOSTICS_ENABLED=false n8n import:workflow --input=automation/n8n_workflow.json
N8N_USER_FOLDER="$PWD/runtime/n8n-profile" N8N_DIAGNOSTICS_ENABLED=false n8n execute --id InsightFlowLocal
```

Alternatively import the JSON in a local n8n editor and click **Execute workflow**. The Manual Trigger sends a new-dataset receipt to `POST http://127.0.0.1:8765/run` with `{"dataset":"orders_dirty.csv","currency":"ILS"}`. Change the basename to process another file in the input directory. A disabled daily Schedule Trigger is included; enable it and activate the workflow only if you want scheduling. No recurring task is activated by this project.

The request invokes: preserve bytes → schema validation → cleaning and audit → DuckDB KPIs → deterministic insights → monthly chart → management.xlsx → management.pdf → execution.json and append-only history.jsonl. Failure produces a non-200 response, saves error details and timestamps, and marks n8n execution failed. Successful execution returns the run ID, hash, counts, duration, KPIs and output path. Each run has a unique directory, so previous reports are preserved.

Without n8n:

```bash
python -m insightflow.cli run data/synthetic/orders_dirty.csv --output runtime
python -m insightflow.cli run data/real/uci_orders.csv --currency GBP --output runtime --source 'UCI Online Retail, Chen 2015, CC BY 4.0'
```

The repository includes a sanitized actual n8n execution receipt in `automation/execution_evidence.json`. It is a received-dataset workflow, not a file-system watcher. The optional schedule reruns the configured file; it does not deduplicate unchanged inputs. Reports are written locally; no email or external sharing step exists. n8n runs on the host Mac; a Docker setup would require an explicit host endpoint and is not covered by this demonstration.
