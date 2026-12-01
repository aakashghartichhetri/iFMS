# iFindMySchool — Dataset Audit Findings

## Audit Status

- Datasets scanned: 8
- Total CSV rows scanned: 359877
- Malformed rows: 0
- Audit execution exit code: 0
- Publication approval: Pending

The total includes overlapping original and filtered
datasets and is not a count of unique entities.

## Dataset Inventory

| Dataset | Rows |
|---|---:|
| Average class size | 12445 |
| Middle school directory | 474 |
| Original cafeteria inspections | 20444 |
| Original collision crashes | 100072 |
| Original collision persons | 93481 |
| Filtered cafeteria inspections | 20371 |
| Filtered under-18 crashes | 40762 |
| Filtered under-18 persons | 71828 |

## School Directory Schema

The historical middle-school directory contains
327 columns and 474 records.

The source school identifier is schooldbn, rather
than dbn.

The auditor must use a source-specific identifier
configuration.

Important source fields include:

- schooldbn
- name
- district
- gradespan
- address
- Postcode
- Borough
- Latitude
- Longitude
- BIN
- BBL
- sharedbuilding
- surveysafety
- totalstudents
- accessibility_description

School identifier, building identifier and property
identifier represent different entities.

The historical middle-school directory is not an
authoritative current elementary-school catalog.

## Collision Reporting Coverage

| Dataset | Earliest observed date | Latest observed date |
|---|---|---|
| Original crashes | 2025-09-02 | 2026-11-03 |
| Original persons | 2025-09-02 | 2026-06-19 |
| Filtered youth crashes | 2021-11-08 | 2026-06-10 |
| Filtered youth persons | 2021-11-08 | 2026-06-10 |

Observed date ranges do not establish continuous
or complete reporting coverage.

## Collision Referential Integrity

| Metric | Original | Filtered youth |
|---|---:|---:|
| Distinct crash IDs | 100072 | 40762 |
| Distinct collision IDs in person records | 27266 | 40762 |
| Matched collision IDs | 27266 | 40762 |
| Person collision IDs without crash | 0 | 0 |
| Crash IDs without matching person | 72806 | 0 |
| Missing crash IDs | 0 | 0 |
| Missing person collision IDs | 0 | 0 |

All collision IDs referenced by the available person
records have corresponding crash records.

However, only approximately 27.2 percent of original
crash IDs have matching person records.

The cause of the coverage difference remains unverified.

The filtered youth files have complete collision ID
matching within the available snapshots.

Unmatched crashes must not be interpreted as crashes
without people or injuries.

## Historical Youth Records

| Year | Crash records | Person records |
|---|---:|---:|
| 2021 | 1430 | 2675 |
| 2022 | 9865 | 17037 |
| 2023 | 9421 | 16639 |
| 2024 | 8759 | 15204 |
| 2025 | 8008 | 13814 |
| 2026 | 3279 | 6459 |

The observed periods for 2021 and 2026 are partial.

These records describe the existing youth collision
subset, not exclusively pedestrian injuries.

Historical completeness has not been verified.

## Cafeteria Inspections

Original observed dates:

2023-11-08 through 2026-11-05.

Filtered observed dates:

2023-11-03 through 2026-10-30.

Inspection identities, facility matching and differences
between source snapshots require further investigation.

Rows must not automatically be counted as distinct
inspection events.

## Required Follow-Up

1. Obtain a verified elementary-school directory.
2. Validate schooldbn uniqueness and completeness.
3. Verify school-to-building and site relationships.
4. Obtain matching all-age collision datasets from 2022 onward.
5. Investigate differences in collision snapshot coverage.
6. Validate person type, age and injury classifications.
7. Validate cafeteria inspection granularity.
8. Obtain relevant 311 and geographic boundary data.
9. Validate class-size grade coverage.
10. Establish reproducible source versions and coverage.

## Publication Restrictions

Structural validation does not establish scientific
validity or complete source coverage.

Missing information must not be interpreted as zero.

No individual child injury probability, school danger
prediction or universal safety ranking is approved
for publication based on this audit.

Original datasets must remain unchanged.