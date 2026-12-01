import hashlib

import pytest

from app.data_audit import audit_file, audit_repository, parse_date


def test_audit_counts_records_without_modifying_input(tmp_path):
    path = tmp_path / "fixture.csv"
    original = (
        b"COLLISION_ID,CRASH_DATE,ZIP CODE\n"
        b"1,01/01/2024,01234\n1,2024-02-01,\n"
        b",bad,01234\n2,,01234\n3,2025-01-01,01234,extra\n"
    )
    path.write_bytes(original)
    report = audit_file(
        path, ("collision_id",), ("collision_id", "crash_date"), "crash_date"
    )
    assert report["record_count"] == 5
    assert report["well_formed_rows"] == 4
    assert report["malformed_rows"] == 1
    assert report["duplicate_candidate_key_rows"] == 1
    assert report["missing_candidate_keys"] == 1
    assert report["blank_counts"]["zip_code"] == 1
    assert report["invalid_nonblank_dates"] == 1
    assert report["records_by_observed_year"] == {2024: 2}
    assert report["sha256"] == hashlib.sha256(original).hexdigest()
    assert path.read_bytes() == original


def test_missing_column_is_not_zero(tmp_path):
    path = tmp_path / "fixture.csv"
    path.write_text("name\nExample\n", encoding="utf-8")
    report = audit_file(path, ("id",), ("id",), "date")
    assert report["missing_expected_columns"] == ["id"]
    assert report["duplicate_candidate_key_rows"] is None
    assert report["invalid_nonblank_dates"] is None


def test_duplicate_normalized_headers_fail(tmp_path):
    path = tmp_path / "fixture.csv"
    path.write_text("ZIP CODE,zip_code\n1,2\n", encoding="utf-8")
    with pytest.raises(ValueError):
        audit_file(path)


def test_quoted_multiline_fields(tmp_path):
    path = tmp_path / "fixture.csv"
    path.write_text('DBN,description\n001,"line 1\nline 2"\n', encoding="utf-8")
    assert audit_file(path, ("dbn",))["record_count"] == 1


def test_missing_files_are_reported(tmp_path):
    report = audit_repository(tmp_path)
    assert len(report["datasets"]) == 8
    assert all("error" in entry for entry in report["datasets"])
    assert not report["publication_approved"]


@pytest.mark.parametrize("value", ["", "bad", "2025-02-30"])
def test_invalid_dates(value):
    assert parse_date(value) is None


def test_middle_school_directory_uses_schooldbn(tmp_path):
    path = tmp_path / "data" / "2021_DOE_Middle_School_Directory_20261107.csv"

    path.parent.mkdir(parents=True)

    path.write_text(
        "schooldbn,name,district,gradespan,address,"
        "Postcode,Latitude,Longitude\n"
        "01M001,Example School,1,K-8,Example Address,"
        "10001,40.75,-73.99\n",
        encoding="utf-8",
    )

    report = audit_repository(tmp_path)

    dataset = next(
        item
        for item in report["datasets"]
        if item["scope"] == "historical_middle_school"
    )

    assert "error" not in dataset
    assert dataset["record_count"] == 1
    assert dataset["candidate_key"] == ["schooldbn"]
    assert dataset["missing_expected_columns"] == []
    assert dataset["missing_candidate_keys"] == 0
    assert dataset["duplicate_candidate_key_rows"] == 0
