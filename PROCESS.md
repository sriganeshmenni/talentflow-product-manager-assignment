# TalentFlow Q3 Product Manager assignment — process record

## What was done

1. **Set up read-only Airtable access.** Credentials were stored locally in
   `.env` and supplied through environment variables. No credential values are
   included in this document or the reports.
2. **Retrieved the eight assignment tables with Python.** The fetcher attempted
   schema discovery, then used the configured table names when the metadata
   endpoint returned HTTP 403. Records were cached locally under `data/raw/`;
   the raw snapshot was not edited during analysis.
3. **Validated and analyzed the local data with Python and Pandas.** Work used
   the cached JSON rather than repeatedly querying Airtable. Data-quality
   findings and the channel and offer calculations are documented in the
   reports listed below.
4. **Prepared the assignment deliverables:**
   - D1 channel analysis: [d1_channel_analysis.md](./reports/d1_channel_analysis.md)
   - D1 offer acceptance analysis: [d1_offer_acceptance_analysis.md](./reports/d1_offer_acceptance_analysis.md)
   - D2 problem and evidence inventory: [d2_problem_evidence_inventory.md](./reports/d2_problem_evidence_inventory.md)
   - D2 prioritized roadmap: [d2_roadmap.md](./reports/d2_roadmap.md)
   - D3 offer acceptance metric specification: [d3_offer_acceptance_metric_spec.md](./reports/d3_offer_acceptance_metric_spec.md)
   - D4 data quality audit and issue register: [data_quality_audit.md](./reports/data_quality_audit.md), [data_quality_issues.csv](./reports/data_quality_issues.csv)
   - D5 executive memo: [d5_executive_memo.md](./reports/d5_executive_memo.md)
5. **Tool disclosure.** GitHub Copilot was used as the coding and analysis
   assistant. Claude Code was not used.

## Data and interpretation limitations

- **Schema metadata:** Airtable schema discovery returned HTTP 403. Actual
  field names were read from record payloads, but field types, options,
  requiredness, and authoritative category definitions could not be verified
  from schema metadata.
- **Findings:** the fetched Findings table contains zero records. No customer
  finding fields or customer feedback can be inferred from that empty table.
- **Historical information:** the snapshot does not contain offer status
  change history, so prior or changed decisions cannot be reconstructed.
  Applications have no observed application-level `Source` field or source
  history; D1 attributed applications through the linked candidate's source.
- **Other quality limitations:** the D4 report documents identifier collisions
  and date-order anomalies. These are not automatically treated as erroneous
  records because the data owner’s business rules and import history are
  unavailable.
- **No invented outcomes:** the offer and hiring rates are snapshot
  calculations, not historical trends. Roadmap estimates are labelled as
  planning assumptions, not engineering-validated estimates. No feature is
  claimed to guarantee more hires or higher offer acceptance.

## Reproducibility

Use the project setup, environment-variable guidance, fetch behavior, and
documented commands in [README.md](./README.md). Install the declared
dependencies from [requirements.txt](./requirements.txt). The documented
PowerShell setup and fetch commands are:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m src.data_fetch
```

Set the required Airtable variables in a private local `.env` as described in
the README. Do not copy their values into source files, command transcripts, or
reports. The schema-only command documented in the README is
`python -m src.data_fetch --schema-only`; schema discovery is expected to
remain unavailable until the required metadata permission is granted.

The D1 reports document their definitions and include reproducible Python
calculations against the cached JSON files. The D4 audit and the D2, D3, and D5
deliverables are saved reports; the README does not document a single command
that regenerates those documents.
