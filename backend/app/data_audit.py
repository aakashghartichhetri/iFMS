"""Read-only inventory of the CSV snapshots in the iFMS repository."""

import argparse
import csv
import hashlib
import json
import re
from collections import Counter
from datetime import date, datetime
from pathlib import Path

# Keys are candidate row identities, not yet approved database constraints.
CRASH_COLUMNS = ("collision_id", "crash_date", "zip_code", "latitude", "longitude")
PERSON_COLUMNS = (
    "unique_id",
    "collision_id",
    "crash_date",
    "person_type",
    "person_age",
    "person_injury",
)
DATASETS = (
    (
        "data/2021_-_2022_Average_Class_Size_by_School_20261107.csv",
        "historical",
        ("dbn", "grade_level", "program_type"),
        (
            "dbn",
            "grade_level",
            "program_type",
            "number_of_students",
            "number_of_classes",
        ),
        None,
    ),
    (
        "data/2021_DOE_Middle_School_Directory_20261107.csv",
        "historical_middle_school",
        ("schooldbn",),
        (
            "schooldbn",
            "name",
            "district",
            "gradespan",
            "address",
            "postcode",
            "latitude",
            "longitude",
        ),
        None,
    ),
    (
        "data/DOHMH_School_Cafeteria_Inspections_(2020-Present)_20261107.csv",
        "snapshot",
        (),
        ("inspectiondate",),
        "inspectiondate",
    ),
    (
        "data/Motor_Vehicle_Collisions_-_Crashes_20261107.csv",
        "snapshot_unverified_coverage",
        ("collision_id",),
        CRASH_COLUMNS,
        "crash_date",
    ),
    (
        "data/Motor_Vehicle_Collisions_-_Person_20261107.csv",
        "snapshot_unverified_coverage",
        ("unique_id",),
        PERSON_COLUMNS,
        "crash_date",
    ),
    (
        "filtered_data/cafeteria_inspections.csv",
        "filtered",
        (),
        ("inspectiondate",),
        "inspectiondate",
    ),
    (
        "filtered_data/collisions_crashes_under18.csv",
        "youth_subset",
        ("collision_id",),
        CRASH_COLUMNS,
        "crash_date",
    ),
    (
        "filtered_data/collisions_person_under18.csv",
        "youth_subset",
        ("unique_id",),
        PERSON_COLUMNS,
        "crash_date",
    ),
)


def normalize_header(value: str) -> str:
    # Supports uppercase, snake_case, spaces and inspection date camel case.
    value = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", value.strip())
    result = re.sub(r"[^a-z0-9]+", "_", value.lower()).strip("_")
    return "inspectiondate" if result == "inspection_date" else result


def parse_date(value: str) -> date | None:
    if not value.strip():
        return None
    value = value.strip()
    try:
        return datetime.fromisoformat(value).date()
    except ValueError:
        try:
            return datetime.strptime(value, "%m/%d/%Y").date()
        except ValueError:
            return None


def sha256_file(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def audit_file(path: Path, keys=(), required=(), date_column=None) -> dict:
    """Audit one file without altering it or returning individual records."""
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        original = next(reader, None)
        if not original:
            raise ValueError("Missing CSV header")
        headers = [normalize_header(x) for x in original]
        if "" in headers or len(headers) != len(set(headers)):
            raise ValueError("Blank or duplicate normalized headers")
        indexes = {name: i for i, name in enumerate(headers)}
        missing = sorted(set(required) - indexes.keys())
        key_indexes = [indexes[k] for k in keys] if set(keys) <= indexes.keys() else []
        date_index = indexes.get(date_column)
        blanks = [0] * len(headers)
        seen = set()
        years = Counter()
        count = malformed = missing_keys = duplicates = invalid_dates = 0
        first_date = last_date = None

        for row in reader:
            count += 1
            if len(row) != len(headers):
                malformed += 1
                continue
            row = [value.strip() for value in row]
            for index, value in enumerate(row):
                if not value:
                    blanks[index] += 1
            if key_indexes:
                key = tuple(row[index] for index in key_indexes)
                if not all(key):
                    missing_keys += 1
                elif key in seen:
                    duplicates += 1
                else:
                    seen.add(key)
            if date_index is not None and row[date_index]:
                parsed = parse_date(row[date_index])
                if parsed is None:
                    invalid_dates += 1
                else:
                    years[parsed.year] += 1
                    first_date = min(first_date, parsed) if first_date else parsed
                    last_date = max(last_date, parsed) if last_date else parsed

    warnings = []
    if missing:
        warnings.append("Missing expected columns; inspect source schema")
    if malformed:
        warnings.append("Rows with unexpected column counts")
    if missing_keys or duplicates:
        warnings.append("Candidate key issues; review record granularity")
    if keys and not key_indexes:
        warnings.append("Candidate key could not be checked")
    if invalid_dates:
        warnings.append("Unparsed nonblank dates")
    if count == 0:
        warnings.append("No data records")
    return {
        "sha256": sha256_file(path),
        "bytes": path.stat().st_size,
        "columns": dict(zip(headers, original, strict=True)),
        "record_count": count,
        "well_formed_rows": count - malformed,
        "malformed_rows": malformed,
        "blank_counts": dict(zip(headers, blanks, strict=True)),
        "missing_expected_columns": missing,
        "candidate_key": list(keys),
        "missing_candidate_keys": missing_keys if key_indexes else None,
        "duplicate_candidate_key_rows": duplicates if key_indexes else None,
        "date_column": date_column if date_index is not None else None,
        "invalid_nonblank_dates": invalid_dates if date_index is not None else None,
        "earliest_observed_date": first_date.isoformat() if first_date else None,
        "latest_observed_date": last_date.isoformat() if last_date else None,
        "records_by_observed_year": dict(sorted(years.items())),
        "warnings": warnings,
    }


def audit_repository(root: Path) -> dict:
    datasets = []
    for relative, scope, keys, required, date_column in DATASETS:
        entry = {"path": relative, "scope": scope}
        try:
            entry.update(audit_file(root / relative, keys, required, date_column))
        except (OSError, UnicodeError, csv.Error, ValueError) as exc:
            # Do not print paths or raw record content from exceptions.
            entry["error"] = type(exc).__name__
        datasets.append(entry)
    return {
        "audit_version": 1,
        "source_coverage_verified": False,
        "publication_approved": False,
        "datasets": datasets,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True, help="Repository root")
    args = parser.parse_args()
    report = audit_repository(args.root)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 1 if any("error" in item for item in report["datasets"]) else 0


if __name__ == "__main__":
    raise SystemExit(main())
