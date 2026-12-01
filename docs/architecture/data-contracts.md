# Data contracts for Brandon, Simon and ACE (draft)

## Brandon: dataset handoff

For each source, deliver cleaned records plus immutable raw snapshot reference and a manifest. Document record grain, field types, primary and foreign key candidates, allowed categories, null/suppression rules, extraction filters, source URL, retrieval timestamp, checksum, code revision, observed and declared periods, coverage, duplicate/orphan counts, and unresolved school/site/facility matches. No raw person-level data in frontend assets. Preserve all-age denominators. For large files use chunked processing or SQL staging rather than committing new bulk files.

## Simon: research handoff

Provide finding ID/version, title, hypothesis, population and unit of analysis, reporting period, sample size, method/model specification, estimates, standard errors and confidence intervals where applicable, p-values where appropriate, validation results, source and methodology versions, interpretation, limitations and review status. For ML additionally document train/test split strategy, leakage prevention, baseline, held-out metrics and fairness/uncertainty checks appropriate to the task. Drafts are not public findings. Association is not necessarily causation.

## ACE: metric interface

`backend/app/schemas/metric.py` is an internal draft Pydantic contract for count and proportion indicators, not a public endpoint. `school_site` means proximity analysis in this initial contract and requires 250 or 500 meters; other scopes forbid a radius. Direct facility/site measures, class size, confidence intervals and other units will receive separate contracts later. The same metric ID/methodology must define consistent scope, age band, outcome and unit before publication. Validate semantic correctness against a future registry and source coverage; schema validation alone cannot do this.

| Metric ID (proposed) | Unit | Calculation |
|---|---|---|
| crashes | crashes | distinct collision IDs in requested scope and period |
| pedestrian_involved_crashes | crashes | distinct crashes with documented pedestrian involvement |
| pedestrian_injuries | persons | distinct injured pedestrian person rows |
| youth_pedestrian_injuries | persons | injured pedestrian rows with known age 0–17 |
| elementary_age_pedestrian_injuries | persons | injured pedestrian rows ages 5–11, proposed pending review |
| youth_pedestrian_injury_share | proportion | youth injured pedestrian persons / all known-age injured pedestrian persons |
| pedestrian_injury_age_coverage | proportion | injured pedestrian rows with known valid age / all eligible injured pedestrian rows |
| infrastructure_requests | requests | distinct approved 311 request IDs |

For proportions, numerator and denominator refer to the same scope, time and eligible population. Unknown age does not count as adult. A zero denominator is unavailable, not zero percent. A valid observed zero is different from unavailable. Status `partial` requires a limitation; comparisons must check period, population, scope, radius, definitions and coverage. Use half-open periods and source version IDs. Suppressed values and their component counts are withheld. Counts are nonnegative integers; proportions are decimal fractions 0–1. `is_fixture` must be explicit; test fixtures must never be published. Source IDs and methodology IDs must resolve to validated registry records before any production publication.

Public API schema, formal metric registry, school catalog contracts, publication gate, exact CSV mappings and physical migrations are subsequent work. Neither the auditor nor the schema approves data for public use.
