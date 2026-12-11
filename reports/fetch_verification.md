# Airtable data-fetch verification

Audit of the raw cache and `fetch_summary.json` from the fetch completed at
`2026-12-11T07:22:59.997137+00:00`. Raw files were inspected without modifying
them. The summary records `schema_discovered: false`.

| Table name / raw file | Summary record count | Actual raw record count | Duplicate count | Pagination verification | Issues found |
|---|---:|---:|---:|---|---|
| Departments — [Departments.json](../data/raw/Departments.json) | 8 | 8 | 0 | Iterator completed; code follows offsets until none remains. Per-page offsets were not saved. | None structurally |
| People — [People.json](../data/raw/People.json) | 14 | 14 | 0 | Iterator completed; code follows offsets until none remains. Per-page offsets were not saved. | None structurally |
| Job Openings — [Job_Openings.json](../data/raw/Job_Openings.json) | 24 | 24 | 0 | Iterator completed; code follows offsets until none remains. Per-page offsets were not saved. | None structurally |
| Candidates — [Candidates.json](../data/raw/Candidates.json) | 300 | 300 | 0 | Iterator completed; code follows offsets until none remains. Per-page offsets were not saved. | None structurally |
| Applications — [Applications.json](../data/raw/Applications.json) | 350 | 350 | 0 | Iterator completed; code follows offsets until none remains. Per-page offsets were not saved. | None structurally |
| Interviews — [Interviews.json](../data/raw/Interviews.json) | 160 | 160 | 0 | Iterator completed; code follows offsets until none remains. Per-page offsets were not saved. | None structurally |
| Offers — [Offers.json](../data/raw/Offers.json) | 36 | 36 | 0 | Iterator completed; code follows offsets until none remains. Per-page offsets were not saved. | None structurally |
| Findings — [Findings.json](../data/raw/Findings.json) | 0 | 0 (`records` is `[]`) | 0 | Iterator completed with an empty result; code follows offsets until none remains. Per-page offsets were not saved. | Empty table; no structural issue detected |
| **Total** | **892** | **892** | **0** |  |  |

## Verification notes

- Every expected raw file exists. Raw counts match the corresponding summary
  counts; cached table names and fetch timestamps also match the summary.
- Every record is a JSON object with a non-empty string record ID and an object
  in `fields`. No duplicate IDs, missing IDs, malformed record objects, or
  malformed `fields` objects were detected.
- The client yields each returned page's records and continues with the
  response's `offset` until no offset is returned
  ([pagination loop](../src/airtable_client.py)). A table is marked successful
  only after the iterator is fully materialized
  ([fetch and summary logic](../src/data_fetch.py)); this supports pagination
  exhaustion for this successful run.
- Airtable page responses and offsets were not persisted, so the exact sequence
  of requests cannot be independently reconstructed from the cache. The API's
  total available-record count at fetch time cannot be verified independently.
- Because schema discovery was unsuccessful, this audit checks JSON and record
  structure only. It cannot determine whether expected business fields are
  missing or whether field values/relationships conform to Airtable's schema.

No product analysis was performed.
