# iFindMySchool — Product scope

Status: elementary-first direction confirmed by product owner; detailed inclusion rules proposed.

**Find Your School. Explore the Facts.**

The initial product helps families discover and compare NYC public elementary schools with accessible, sourced information. Include active public schools verified to serve at least one K–5 grade as a proposed rule; include K–8 schools when eligible, but distinguish school-wide metrics from elementary-only metrics. Charter, specialized and early-childhood-only inclusion requires team agreement. Middle-school-only and high-school-only schools are outside v1. Do not infer eligibility from names or historical directories.

## Product surfaces

- `/`: homepage and search entry point
- `/schools`: searchable, paginated school catalog and filters
- `/schools/[id]`: profiles, sites, education, geographic context, coverage
- `/map`: school markers and approved aggregate geographic layers
- `/compare`: up to four schools, comparable measurements only
- `/research`: validated findings and limitations
- `/about` and `/methodology`: sources, definitions, privacy, accessibility
- `/status`: existing technical diagnostic, not a safety rating

## Research scope

Traffic: distinct reported crashes, pedestrian-involved crashes, injured pedestrian persons, youth and proposed elementary-age subgroups. Under 18 is a youth cohort; ages 5–11 are a proposed analytical approximation, not school attendance. Do not equate non-occupant with pedestrian. Preserve all-age denominators and unknown ages. Separate fatalities and nonfatal injury outcomes. Exposure-based risk is not inferable from crash records alone.

Geography: reported ZIP, versioned district polygons, and 250/500 m buffers around validated physical sites. ZIP, ZCTA, school district and attendance zone differ. Proximity does not establish involvement of schools or their students. Sort by documented indicators, not overall safety scores.

Education: verified grade coverage, class size, school climate, enrollment and school-reported incidents. Cafeteria findings attach to verified facilities/sites; 311 requests are reports, not proof of hazards.

Retain 2022 onward where available. Proposed comparison years: 2023–2025, subject to coverage. Show 2026 year-to-date separately; distinguish academic and calendar years. Never fabricate values or substitute zeros for missing data.

## Ownership

Brandon: acquire, clean, match and validate sources. Simon: statistical methods, denominators, model validation and research approval. ACE: application, contracts, database, UX, tests, deployment. Team agrees publication rules. No accounts, universal safety score, unvalidated predictions, student tracking or emergency monitoring in v1.
