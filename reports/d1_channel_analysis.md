# D1 evidence analysis: hiring source and the 26.9% claim

## Definitions and source attribution

Counts are from the current `data/raw/` JSON snapshot:

- **Candidate count:** distinct Airtable Candidate records, counted by the
  record-level `id`; source is the observed `Candidates.Source` field.
- **Application count:** distinct Airtable Application records, counted by
  record-level `id`. There is no `Source` field in the observed Applications
  payload, so each application is attributed through its single linked
  Candidate's `Source`.
- **Hired application:** an Application record with `Stage == "Hired"`.
- **Hired candidate:** a distinct Candidate record linked to at least one Hired
  application. A candidate with two Hired applications counts once here and
  twice in the application count.
- Source contribution among hires is `source hires / all hires` at the
  explicitly stated candidate or application level.

All 300 Candidates have a nonblank Source. All 350 Applications have exactly
one valid Candidate link, and all linked candidates have a nonblank Source.
Thus no source was missing or unknown in the observed snapshot. Source is a
candidate-level field, however; it may not represent the channel for every
subsequent application or an attribution model such as first-touch/last-touch.

## Counts and contribution by observed source

| Source | Candidates | % of 300 candidates | Applications | % of 350 applications | Hired candidates | % of 24 hired candidates | Hired applications | % of 26 hired applications |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Agency | 35 | 11.67% | 35 | 10.00% | 4 | 16.67% | 4 | 15.38% |
| Campus | 4 | 1.33% | 4 | 1.14% | 0 | 0.00% | 0 | 0.00% |
| Career Site | 31 | 10.33% | 31 | 8.86% | 5 | 20.83% | 5 | 19.23% |
| Job Board | 191 | 63.67% | 236 | 67.43% | 7 | 29.17% | 7 | 26.92% |
| LinkedIn | 31 | 10.33% | 31 | 8.86% | 3 | 12.50% | 3 | 11.54% |
| Referral | 8 | 2.67% | 13 | 3.71% | 5 | 20.83% | 7 | 26.92% |
| **Total** | **300** | **100.00%** | **350** | **100.00%** | **24** | **100.00%** | **26** | **100.00%** |

Two candidates have two Hired applications each, accounting for the difference
between 24 distinct hired candidates and 26 Hired application records. Both
additional application records are attributed to Referral. Candidate-level and
application-level hire counts therefore answer different questions and must
not be interchanged.

## Assessment of the VP's claim

- **“Job boards are the biggest hiring channel”:** the exact `Job Board`
  category is largest by candidate volume (191) and application volume (236).
  It is also largest by distinct hired candidates (7, ahead of the next sources
  at 5). By Hired application records, however, Job Board is **tied** with
  Referral: 7 each. It is not the unique leader at that level.
- **“Account for 26.9% of hires”:** reproducible as **7 Job Board Hired
  applications / 26 Hired applications = 26.923%, rounded to 26.9%**. Referral
  also contributes 7/26 = 26.923%. At the distinct-candidate level, the
  Job Board share is **7/24 = 29.17%**, not 26.9%.
- `LinkedIn` is a separate observed Source value. The data does not define
  whether it should be grouped under “job boards,” so it is not combined with
  `Job Board` in the reported figures. Any broader taxonomy would change the
  result and requires an explicit mapping.

## Duplicate Application ID impact

D4 found four duplicated `Applications.Application ID` pairs (8 records).
Every duplicated pair consists of different candidate/opening combinations;
none of the eight records is marked Hired, and all eight are attributed to
Job Board.

The counts above use the unique Airtable record-level `id`, not the duplicated
business `Application ID`. This preserves all 350 distinct application
records. Deduplicating on `Application ID` would incorrectly remove four
different applications: total applications would fall to 346 and Job Board
applications to 232. Its application share would change from 236/350 = 67.43%
to 232/346 = 67.05%. The 26 Hired application count and 7 Job Board hires are
unchanged because none of the duplicated-ID records is Hired. These collisions
still make joins or groupings on `Application ID` unsafe.

## Reproducible Python calculation

Run from the project root. It counts record-level IDs and uses the observed
candidate link and stage fields; it does not deduplicate on `Application ID`.

```python
import json
from collections import Counter, defaultdict
from pathlib import Path

raw = Path("data/raw")

def records(filename):
    return json.loads((raw / filename).read_text(encoding="utf-8"))["records"]

candidates = records("Candidates.json")
applications = records("Applications.json")
candidate_by_id = {row["id"]: row["fields"] for row in candidates}
assert len(candidate_by_id) == len(candidates)

candidate_source = {
    record_id: fields["Source"]
    for record_id, fields in candidate_by_id.items()
}
assert all(isinstance(source, str) and source.strip() for source in candidate_source.values())
candidate_counts = Counter(candidate_source.values())
application_counts = Counter()
hired_application_counts = Counter()
hired_candidate_ids = defaultdict(set)
application_ids = set()
applications_by_business_id = defaultdict(list)

for application in applications:
    application_ids.add(application["id"])
    fields = application["fields"]
    candidate_links = fields["Candidate"]
    assert len(candidate_links) == 1
    candidate_id = candidate_links[0]
    source = candidate_source[candidate_id]
    application_counts[source] += 1
    business_id = fields.get("Application ID")
    if business_id:
        applications_by_business_id[str(business_id).strip().casefold()].append(
            (application["id"], source, fields.get("Stage"))
        )
    if fields.get("Stage") == "Hired":
        hired_application_counts[source] += 1
        hired_candidate_ids[source].add(candidate_id)

assert len(application_ids) == len(applications)
duplicate_business_id_groups = {
    key: rows
    for key, rows in applications_by_business_id.items()
    if len(rows) > 1
}
hired_candidate_counts = {
    source: len(ids) for source, ids in hired_candidate_ids.items()
}
total_hired_candidates = len(set().union(*hired_candidate_ids.values()))
total_hired_applications = sum(hired_application_counts.values())

for source in sorted(candidate_counts):
    print(
        source,
        "candidates", candidate_counts[source],
        "candidate_pct", round(100 * candidate_counts[source] / len(candidates), 2),
        "applications", application_counts[source],
        "application_pct", round(100 * application_counts[source] / len(applications), 2),
        "hired_candidates", hired_candidate_counts.get(source, 0),
        "hired_applications", hired_application_counts[source],
        "hired_candidate_pct",
        round(100 * hired_candidate_counts.get(source, 0) / total_hired_candidates, 2),
        "hired_application_pct",
        round(100 * hired_application_counts[source] / total_hired_applications, 2),
    )

duplicate_rows = [
    row
    for rows in duplicate_business_id_groups.values()
    for row in rows
]
print({
    "duplicate_application_id_groups": len(duplicate_business_id_groups),
    "records_in_duplicate_groups": len(duplicate_rows),
    "duplicate_group_records_marked_hired": sum(row[2] == "Hired" for row in duplicate_rows),
    "duplicate_group_sources": dict(Counter(row[1] for row in duplicate_rows)),
})
```

The observed record-level totals are 300 candidates, 350 applications, 24
distinct hired candidates, and 26 Hired applications.

## Limitations

`Source` is carried from the linked Candidate rather than stored on each
Application. There is no source history or formal channel taxonomy in the
available data. Hired is defined from the current Application stage; the
snapshot has no hire-date field for defining a time-bounded cohort. Findings
records are empty, and Airtable schema metadata was unavailable.
