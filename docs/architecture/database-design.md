# Logical database design and physical constraints (draft)

This is a specification, not a migration. Source schemas and key granularity must be audited before physical migrations are finalized. PostgreSQL and PostGIS are not installed by this milestone.

```mermaid
erDiagram
    SCHOOLS ||--o{ SCHOOL_SITE_ASSIGNMENTS : occupies
    SCHOOL_SITES ||--o{ SCHOOL_SITE_ASSIGNMENTS : hosts
    SCHOOLS ||--o{ SCHOOL_GRADES : offers
    SCHOOLS ||--o{ SCHOOL_ENROLLMENT : records
    SCHOOLS ||--o{ SCHOOL_INCIDENT_METRICS : reports
    SCHOOLS ||--o{ CLASS_SIZE_METRICS : has
    SCHOOLS ||--o{ SCHOOL_SURVEY_METRICS : has
    CRASH_EVENTS ||--o{ COLLISION_PERSONS : includes
    SCHOOL_SITES ||--o{ SITE_CRASH_MATCHES : near
    CRASH_EVENTS ||--o{ SITE_CRASH_MATCHES : matched
    SCHOOL_SITES ||--o{ SITE_YEAR_METRICS : has
    METRIC_DEFINITIONS ||--o{ SITE_YEAR_METRICS : defines
    GEOGRAPHIC_AREAS ||--o{ AREA_YEAR_METRICS : has
    SOURCE_REGISTRY ||--o{ SOURCE_VERSIONS : versions
    SOURCE_VERSIONS ||--o{ SOURCE_COVERAGE : documents
    SCHOOL_SITES ||--o{ SITE_CAFETERIA_ASSIGNMENTS : hosts
    CAFETERIA_ESTABLISHMENTS ||--o{ SITE_CAFETERIA_ASSIGNMENTS : occupies
    CAFETERIA_ESTABLISHMENTS ||--o{ CAFETERIA_INSPECTIONS : inspected
    CAFETERIA_INSPECTIONS ||--o{ CAFETERIA_VIOLATIONS : contains
```

## Table contracts and grain

| Table | One row means | Proposed identity / constraints |
|---|---|---|
| schools | institution | internal PK; unique verified DBN where applicable; preserve source aliases |
| school_sites | physical location | internal PK; verified building/location ID where available; geography point SRID 4326 nullable |
| school_site_assignments | institution-to-site time interval | FK school + site; unique assignment interval; end exclusive > start; allow simultaneous distinct sites |
| school_grades | school, grade, period | unique school/grade/period |
| school_enrollment | school and defined population/period | unique school/cohort/period/release; nonnegative count or null |
| class_size_metrics | school/grade/program/period | unique grain after source review; decimal value or null |
| school_survey_metrics | school/question/population/period | include response counts and definitions; suppressed remains null |
| school_incident_metrics | school/category/period | nonnegative count or null; suppression and definitions |
| crash_events | unique recorded crash | unique collision_id in a release; date; reported ZIP text; geography nullable |
| collision_persons | source person row | source unique_id in release; collision_id FK; age nullable; person_type and injury outcome; restricted access |
| service_requests | unique 311 request | source unique_key in release; category, date, reported ZIP, geographic point |
| crime_events | validated source event | source-specific identity pending; date and geography; restricted fields |
| geographic_areas | geography/version | unique type/code/boundary version; multipolygon geometry |
| site_crash_matches | site/event/method/release match | unique site + crash + methodology + release; FKs; distance_m >=0; typed matches preserve referential integrity |
| cafeteria_establishments | verified facility | source-specific facility identity, separate from school DBN |
| cafeteria_inspections | inspection event | source inspection ID or reviewed composite key; FK facility |
| cafeteria_violations | violation record | FK inspection; key and grain after source review |
| site_cafeteria_assignments | facility/site/interval | FKs and validity range |
| metric_definitions | metric/method version | unique metric ID and methodology version; unit, cohort, numerator/denominator rules |
| site_year_metrics | site/metric/period/radius/release | unique full grain; radius in 250,500 for proximity; value and status consistent |
| area_year_metrics | area/metric/period/release | unique full grain; distinguish reported ZIP from polygon-based areas |
| research_findings | versioned research output | finding/version identity, methodology, provenance, validation and publication status |
| model_results | evaluated model version | evaluation data version, metrics, assumptions, limitations, publication status |
| source_registry | authoritative dataset | unique source key, official URL |
| source_versions | retrieved snapshot | FK source; checksum, retrieval and extraction metadata |
| source_coverage | source/version and population/geography/period | explicit completeness state and limitations |
| ingestion_runs | batch attempt | status, code revision, timestamps and validation outcome |

`site_event_matches` is the logical family; start with typed `site_crash_matches`, extend with separate service/crime tables if needed, rather than an unconstrained polymorphic event FK. Snapshot versions and release identity must be reflected in keys and FKs; choose either versioned event storage or current tables plus immutable source snapshots and derived releases before migrations. A release manifest links source versions and methodology versions; publish atomically. Define junction tables to support multiple source versions per metric/research output. Do not cascade-delete published analytical history by accident.

## Indexes and spatial semantics

- B-tree on school identifiers, normalized names (consider trigram only after profiling), ZIP, borough, dates and foreign keys used in joins. Use explicit deterministic order for search.
- GiST on validated geography columns, with `ST_DWithin` in meters; point construction is longitude then latitude. Missing coordinates stay null; invalid/out-of-region coordinates are flagged, not invented.
- Test boundary inclusion, overlapping school buffers, school relocation, duplicate person joins, missing coordinates and historical assignment intervals. Straight-line radius is not walking distance.
- Avoid computing citywide totals by summing overlapping site counts. Count distinct event IDs in the requested scope. Prefer explicit reporting periods [start, end).
- Verify representative query plans before adding indexes. Plan publication, backup and restoration before production.

## Open gates

Current elementary-school roster, school-site history, exact facility and inspection keys, all-age crash/person coverage, district boundary version, school type policy, reporting periods and age cohort require validation. No DB migrations until a first slice's source grain and keys are reviewed.
