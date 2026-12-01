# Phase 2B — Runbook

From repository root, use the already installed backend virtual environment. No new dependencies are needed for this slice.

```bash
cd backend
source .venv/bin/activate
python -m pip check
python -m ruff format app/data_audit.py app/schemas/metric.py tests/test_data_audit.py tests/test_metric.py
python -m ruff check app tests
python -m ruff format --check app tests
python -m pytest -v
```

The new suite contains 24 fixture-based cases; the existing four health tests should remain. A local run is required to verify the combined suite. Generate the audit report outside the repository:

```bash
AUDIT_DIR=$(mktemp -d)
python -m app.data_audit --root .. > "$AUDIT_DIR/dataset-audit.json"
echo $?
echo "$AUDIT_DIR/dataset-audit.json"
```

Run `echo $?` immediately after the Python command. Exit 1 means a file could not be read or parsed. Exit 0 means files were scanned, not that there were no warnings. Inspect the JSON for warnings and coverage. The auditor counts parsed logical CSV records (not physical lines), reports structurally malformed rows, blank fields among well-formed rows, candidate duplicate keys, observed date ranges and SHA-256 checksums. It does not clean data, deduplicate, validate every field, establish FK coverage or confirm provenance. Candidate key uniqueness can be inappropriate for some source grains. Header aliases and date formats may need revision after seeing real files. Missing dates are represented in blank counts; unparsed dates are counted separately. Exact duplicate detection stores distinct candidate keys in memory; adapt to a disk-backed SQL staging approach before full multimillion-row imports. Run on stable snapshots, not files being edited concurrently. Do not commit bulk audit artifacts.

Review each dataset with Brandon and Simon. Validate source completeness, granularity, identifiers, missingness and research denominators. An audit is never publication approval. Record team decisions and unresolved issues in follow-up docs. Do not claim the physical database is implemented or all data are verified.

Frontend regression check (from frontend directory, stop dev server before build): `npm run lint && npm run typecheck && npm run build`. Then start backend and production frontend separately and verify `/`, `/status`, and backend stop/restart. No frontend files change in this slice.
