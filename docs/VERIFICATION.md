# Verification record

Date: 13 December 2026. Host: Apple Silicon macOS, Python 3.12.16. See the exact installed dependencies in `requirements.txt`.

## Automated checks

Latest saved full run: **78 passed in 8.96s**. Raw pytest output: [test-results.txt](test-results.txt). Ruff lint passed and all Python files passed the format check. The suite includes all eight Streamlit pages, category and date recalculation, real/dirty demo profit availability, report generation, every portfolio SQL query and the manually calculated 330-revenue / 180-profit reference.

## Final functional checks

| Check | Observed result |
|---|---|
| Local application launch | Streamlit served at http://127.0.0.1:8501 |
| Clean upload in actual browser | orders_clean.csv accepted: 4,826 lines, zero quarantine and duplicates |
| Dirty upload in actual browser | 4,829 input; 4,817 accepted; 10 quarantined; 2 duplicate copies excluded |
| Original preservation | Tested by frame equality; untouched uploaded bytes downloadable; CLI input hashed and saved |
| Manual reference reconciliation | Revenue 330, profit 180, AOV 110, return share 20%, repeat rate 50%; January 230, February 100 |
| Category filter | Selecting Home changed scope to 1,815 lines and revenue to ILS 802,404 (rounded display) |
| Date filter | Automated Streamlit test confirmed recalculation after restricting to 2025 |
| SQL Explorer in browser | Production executive query returned actual 1,652,954.50 revenue, 2,400 orders and 942,660.50 gross profit |
| SQL safety | Tests rejected writes, multiple statements, ATTACH, external reads and configuration changes |
| Real dataset | UCI demo rendered; absent costs correctly left profit unavailable |
| Reports in browser | Generate button produced both Excel and PDF download controls |
| Excel report | Reopened with openpyxl, values reconciled; all seven sheet header regions rendered and inspected using Artifact Tool; native chart retained |
| PDF report | Both pages rendered with Poppler and visually inspected; numeric text verified with pypdf |
| CLI workflow | Successful reports plus saved originals, findings, timestamps, hash, outcomes and error history |
| n8n import and execution | Imported into isolated temporary profile, then `n8n execute --id InsightFlowLocal` completed successfully; actual receipt in automation/execution_evidence.json |
| Browser screenshots | Captured overview, dirty-data audit, customer analysis, SQL and report screens |
| Performance | Three measured trials each for 1k, 10k and 50k lines; raw trials in benchmarks.json |
| Public repository / GitHub Actions | **Public repository and topics created. Source push blocked by missing GitHub workflow OAuth scope; CI and remote-clone validation remain pending authentication.** |

## Optional local AI

The installed Ollama model was exercised with synthetic, verified metrics. The implementation uses a strict output schema and validates every choice before displaying approved wording. The latest actual outcome is in [ollama-verification.json](ollama-verification.json). Unavailable or invalid model output falls back to deterministic signals. This is deliberately narrower than unrestricted text generation.

## Limits of this verification

Benchmarks measure in-memory cleaning and dashboard SQL queries only, excluding data generation, reading, reporting and browser rendering. Screenshot files show the real app at capture time. The GIF is a slideshow of real captured application screens, not a continuous recording. Excel was checked through file inspection and rendered previews; a native Excel opening could not be verified through the available UI controls. No account settings, active schedules, paid services or LinkedIn post were created.


## Additional publication checks

A separate clone of the audited **local** Git snapshot installed all 50 pinned dependencies in a new isolated environment. It passed 78 tests in 24.33 seconds, Ruff lint and formatting. Its Streamlit server was launched on a temporary localhost port and the browser showed the expected calculated metrics. Its dirty-data CLI run succeeded and generated both reports in 2.7095 seconds. This is a local-snapshot validation, not yet a claim about cloning the published remote.

The existing Obsidian vault now contains a dedicated InsightFlow archive with 27 Markdown notes, 15 SQL explanations, reports, screenshots and workflow evidence. Hash comparison verified 145 unrelated notes were unchanged. The index was opened and verified in Obsidian reading view.
