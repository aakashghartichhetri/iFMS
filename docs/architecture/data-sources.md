# iFindMySchool — Data sources

Status: candidates; local snapshot coverage and authoritative completeness not yet verified.

| Source | Official reference | Role |
|---|---|---|
| NYCPS elementary directory | https://infohub.nyced.org/reports/admissions-and-enrollment/directory-data | P0 primary school catalog |
| School point locations | https://data.cityofnewyork.us/d/jfju-ynrr | P0 site coordinates; validate dates and identifiers |
| Motor vehicle crashes | https://data.cityofnewyork.us/d/h9gi-nx95 | P0 event counts and geography |
| Motor vehicle collision persons | https://data.cityofnewyork.us/d/f55k-p6yu | P0 person outcomes and age |
| Cafeteria inspections | https://data.cityofnewyork.us/d/5ery-qagt | P1 facility-level findings |
| 311 service requests | https://data.cityofnewyork.us/d/erm2-nwe9 | P1 reported infrastructure context |
| Class size | https://infohub.nyced.org/reports/government-reports/class-size-reports | P1 grade-specific class size |
| NYC School Survey | https://www.schools.nyc.gov/about-us/reports/school-quality/nyc-school-survey/ | P1 survey context |
| Enrollment | https://infohub.nyced.org/reports/students-and-schools/school-quality/information-and-data-overview | P1 enrollment context |
| NYSED SSEC | https://www.nysed.gov/student-support-services/school-safety-and-educational-climate-ssec-incident-data | P1 incident candidate; check suppression and coverage |

School district and ZCTA boundary versions, and NYPD crime complaint sources, require separate validation before adoption.

## Existing repository snapshots

The eight exact paths audited by `backend/app/data_audit.py` are the five original CSVs in `data/` and three outputs in `filtered_data/`. The historical middle-school directory is supplemental. The class-size header inspected on GitHub includes DBN, grade, program and student/class counts. Do not infer elementary coverage from that header. The collision files named original snapshots are not proven all-age or complete. Under-18 filtered files cannot establish all-age denominators. Existing filtering uses a moving cutoff, and its inputs differ from checked-in file paths; preserve it and document its provenance rather than running it blindly.

## Required metadata for each approved snapshot

Source ID and URL; actual retrieval time; file checksum; extraction query and sampling/filter rules; declared reporting period; source revision; geography and population coverage; row granularity; identifier definitions; licensing/usage; missing and suppressed values; QA results; ingestion code revision and publication approval. Local observed earliest/latest dates do not prove full coverage. An audit pass does not establish accuracy.

Preserve raw bytes; keep future bulk data outside Git. Do not publish individual-level records. Validate source-to-school matching and source grain before deriving metrics.
