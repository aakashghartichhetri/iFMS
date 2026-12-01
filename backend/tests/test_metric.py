import pytest
from pydantic import ValidationError

from app.schemas.metric import MetricRecord


def fixture():
    return {
        "metric_id": "fixture_crashes",
        "scope": {"kind": "school_site", "entity_id": "fixture-site", "radius_m": 250},
        "period": {
            "start": "2025-01-01",
            "end_exclusive": "2026-01-01",
            "kind": "calendar_year",
        },
        "status": "available",
        "unit": "crashes",
        "value": 0,
        "source_version_ids": ["fixture-source"],
        "methodology_version": "draft-1",
        "is_fixture": True,
    }


def test_verified_zero_is_allowed():
    assert MetricRecord.model_validate(fixture()).value == 0


def test_missing_value_is_preserved():
    record = fixture() | {
        "status": "not_available",
        "value": None,
        "limitations": ["Fixture missing coverage"],
    }
    assert MetricRecord.model_validate(record).value is None


@pytest.mark.parametrize(
    "changes",
    [
        {"status": "suppressed", "value": 0, "limitations": ["Suppressed"]},
        {"status": "available", "value": None},
        {"status": "partial"},
        {"value": -1},
        {"value": 1.5},
        {"value": True},
        {"value": float("nan")},
        {"source_version_ids": []},
        {"scope": {"kind": "district", "entity_id": "fixture", "radius_m": 250}},
        {"scope": {"kind": "school_site", "entity_id": "fixture"}},
        {
            "period": {
                "start": "2025-02-01",
                "end_exclusive": "2026-01-01",
                "kind": "calendar_year",
            }
        },
        {"unit": "proportion", "value": 0.5, "numerator": 5, "denominator": 0},
        {"unit": "proportion", "value": 0.5, "numerator": 4, "denominator": 10},
    ],
)
def test_invalid_metric_is_rejected(changes):
    with pytest.raises(ValidationError):
        MetricRecord.model_validate(fixture() | changes)


def test_valid_proportion():
    record = fixture() | {
        "unit": "proportion",
        "value": 0.4,
        "numerator": 4,
        "denominator": 10,
    }
    assert MetricRecord.model_validate(record).value == 0.4
