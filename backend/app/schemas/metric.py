"""Draft internal metric contract; not exposed through the public API yet."""

from datetime import date
from math import isclose
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

NonNegativeInt = Annotated[int, Field(strict=True, ge=0)]
NonEmpty = Annotated[str, Field(min_length=1, pattern=r"\S")]


class MetricScope(BaseModel):
    model_config = ConfigDict(extra="forbid")

    kind: Literal["school", "school_site", "reported_zip", "district", "borough"]
    entity_id: NonEmpty
    radius_m: Literal[250, 500] | None = None

    @model_validator(mode="after")
    def validate_radius(self) -> Self:
        if (self.kind == "school_site") != (self.radius_m is not None):
            raise ValueError("Only school_site metrics require a radius")
        return self


class ReportingPeriod(BaseModel):
    model_config = ConfigDict(extra="forbid")

    start: date
    end_exclusive: date
    kind: Literal["calendar_year", "academic_year", "year_to_date", "custom"]

    @model_validator(mode="after")
    def validate_dates(self) -> Self:
        if self.start >= self.end_exclusive:
            raise ValueError("Reporting period must have positive duration")
        if self.kind == "calendar_year" and (
            self.start.month != 1
            or self.start.day != 1
            or self.end_exclusive.month != 1
            or self.end_exclusive.day != 1
            or self.end_exclusive.year != self.start.year + 1
        ):
            raise ValueError("Calendar year must span exactly January to January")
        if self.kind == "year_to_date" and (
            self.start.month != 1
            or self.start.day != 1
            or self.end_exclusive.year != self.start.year
        ):
            raise ValueError("Year-to-date must span part of a calendar year")
        return self


class MetricRecord(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)

    metric_id: NonEmpty
    scope: MetricScope
    period: ReportingPeriod
    status: Literal[
        "available", "partial", "not_available", "suppressed", "not_applicable"
    ]
    unit: Literal[
        "crashes", "persons", "requests", "inspections", "incidents", "proportion"
    ]
    value: NonNegativeInt | Annotated[float, Field(strict=True, ge=0)] | None
    numerator: NonNegativeInt | None = None
    denominator: NonNegativeInt | None = None
    source_version_ids: list[NonEmpty] = Field(default_factory=list)
    methodology_version: NonEmpty
    limitations: list[NonEmpty] = Field(default_factory=list)
    is_fixture: Annotated[bool, Field(strict=True)]

    @model_validator(mode="after")
    def validate_measurement(self) -> Self:
        observed = self.status in {"available", "partial"}
        if observed != (self.value is not None):
            raise ValueError("Numeric values require available or partial status")
        if self.status != "available" and not self.limitations:
            raise ValueError("Non-available or partial metrics require limitations")
        if not observed:
            if self.numerator is not None or self.denominator is not None:
                raise ValueError("Unavailable metrics cannot expose component counts")
            return self
        if not self.source_version_ids:
            raise ValueError("Observed metrics require source versions")
        if self.unit == "proportion":
            if self.numerator is None or not self.denominator:
                raise ValueError(
                    "Proportions require numerator and positive denominator"
                )
            if self.numerator > self.denominator or not isclose(
                self.value,
                self.numerator / self.denominator,
                rel_tol=1e-9,
                abs_tol=1e-12,
            ):
                raise ValueError(
                    "Proportion must equal numerator divided by denominator"
                )
        elif (
            not isinstance(self.value, int)
            or self.numerator is not None
            or self.denominator is not None
        ):
            raise ValueError(
                "Count metrics require an integer and no proportion components"
            )
        return self
