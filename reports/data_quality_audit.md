# TalentFlow Airtable data quality audit

## Scope and method

This audit covers the eight cached Airtable tables in `data/raw/` and the
fetch summary dated `2026-12-11T07:22:59.997137+00:00`. It is based on the
actual field names and values present in the JSON record payloads. Raw files
were not modified. No product metrics or recommendations were calculated.

The fetch summary says `schema_discovered: false`, and the Findings table has
zero rows. Accordingly, required-field rules, Airtable field types/options, and
the cause or intended use of Findings cannot be established. Missing counts
below count absent field keys, explicit nulls, blank strings, or empty
relationship arrays, as applicable. A field key omitted from an Airtable record
is not assumed to be erroneous: empty linked-record fields are omitted by the
API, and many milestone fields are conditional on process stage.

| Table | Records | Raw file |
|---|---:|---|
| Departments | 8 | [Departments.json](../data/raw/Departments.json) |
| People | 14 | [People.json](../data/raw/People.json) |
| Job Openings | 24 | [Job_Openings.json](../data/raw/Job_Openings.json) |
| Candidates | 300 | [Candidates.json](../data/raw/Candidates.json) |
| Applications | 350 | [Applications.json](../data/raw/Applications.json) |
| Interviews | 160 | [Interviews.json](../data/raw/Interviews.json) |
| Offers | 36 | [Offers.json](../data/raw/Offers.json) |
| Findings | 0 | [Findings.json](../data/raw/Findings.json) |
| **Total** | **892** | |

## Observed field inventory

These are field keys found in the records' `fields` objects. They are observed
data, not a substitute for Airtable schema metadata.

| Table | Observed fields |
|---|---|
| Departments | Code; Headcount Budget; Job Openings; Location; Name; People |
| People | Applications as Recruiter; Department; Full Name; Interviews; Joined On; Referrals Made; Reqs as Hiring Manager; Reqs as Recruiter; Role; Work Email |
| Job Openings | Applications; Department; Employment Type; Headcount; Hiring Manager; Level; Location; Opened On; Recruiter; Req ID; Salary Band Max; Salary Band Min; Status; Target Close; Title |
| Candidates | Applications; Candidate ID; City; Created On; Current CTC; Current Company; Email; Expected CTC; Full Name; Notice Period Days; Notes; Phone; Source; Years Experience |
| Applications | Application ID; Applied On; Candidate; Closed On; Final Interview On; First Interview On; Interviews; Offered On; Offers; Opening; Recruiter; Referred By; Rejection Reason; Screened On; Stage; Status |
| Interviews | Application; Completed On; Feedback; Interview ID; Interviewer; Outcome; Recommendation; Round; Scheduled On; Score |
| Offers | Application; Base CTC; Decision On; Decline Reason; Joining Bonus; Offer ID; Offered On; Proposed Start Date; Status |
| Findings | No fields available because there are no records and schema discovery failed. |

## Five most important findings

1. **Duplicate application business identifiers (confirmed):** 4 repeated
   `Application ID` groups affect 8 of 350 records (2.29%). Each repeated pair
   points to different candidate/opening combinations, so these are identifier
   collisions, not identical duplicate rows. Grouping or joining on this field
   can conflate distinct applications.
2. **Candidate/application chronology (potential):** 90 of 350 linked
   applications (25.71%) have `Candidates.Created On` after `Applications.Applied
   On`. Historical imports or delayed profile creation could explain this, but
   the sequence makes time-to-hire and cohort interpretation less reliable.
3. **Interview date ordering (potential):** 4 of 142 interviews with both dates
   (2.82%; 4/160 records overall) have `Completed On` earlier than `Scheduled
   On`. Three are marked `Completed` and one `No Show`. These records can distort
   interview-duration or event chronology analysis.
4. **Accepted-offer chronology (potential):** 4 of 26 `Accepted` offers (15.38%)
   have `Decision On` after `Proposed Start Date`. Late acceptance or date
   revisions may explain this; without a business rule or change history, it
   cannot be called a confirmed error.
5. **Possible candidate duplicates:** 6 pairs (12 of 300 candidates, 4.00%)
   share normalized `Full Name` and `Phone`, while each pair has distinct
   `Candidate ID` and `Email`. These may be separate people sharing contact
   details or duplicate profiles; do not merge without review.

## Missing values and field coverage

There were **no explicit JSON nulls or whitespace-only strings** in the
populated fields audited. The missingness below is primarily omitted field
keys. Percentages use the table's row count as denominator.

| Table | Field(s) | Missing | Percent | Interpretation |
|---|---|---:|---:|---|
| People | Applications as Recruiter | 10/14 | 71.43% | Reverse-link field absent where no linked applications are present. |
| People | Interviews | 8/14 | 57.14% | Reverse-link field absent where no linked interviews are present. |
| People | Referrals Made | 2/14 | 14.29% | Reverse-link field absent where no linked applications are present. |
| People | Reqs as Hiring Manager | 10/14 | 71.43% | Reverse-link field absent where no linked openings are present. |
| People | Reqs as Recruiter | 10/14 | 71.43% | Reverse-link field absent where no linked openings are present. |
| Candidates | Notes | 63/300 | 21.00% | Completeness gap only if this free-text field is required; that rule is unavailable. |
| Applications | Closed On | 105/350 | 30.00% | Exactly the 105 `Active` applications; all 245 `Closed` applications have a date. |
| Applications | Final Interview On | 300/350 | 85.71% | Present on 50 records; appears stage-dependent, but no required-stage rule is available. |
| Applications | First Interview On; Interviews | 207/350 each | 59.14% | Both are absent on the same 207 records; 143 applications have interview links and first-interview dates. |
| Applications | Offered On; Offers | 314/350 each | 89.71% | Both are absent on the same 314 records; all 36 application records with offers have Offered On. |
| Applications | Referred By | 323/350 | 92.29% | 27 records have a referrer; all 27 links resolve to People and match the inverse link. |
| Applications | Rejection Reason | 132/350 | 37.71% | All 200 `Rejected` and 14 `Withdrawn` records have a reason; 4 other-stage records also have one. |
| Applications | Screened On | 71/350 | 20.29% | 45 `Applied` and 26 `Rejected` records lack the date; no rule establishes screening as mandatory before rejection. |
| Interviews | Completed On; Feedback; Recommendation; Score | 18/160 each | 11.25% | The same 18 records lack all four; they are 7 `No Show`, 5 `Rescheduled`, and 6 `Cancelled` interviews. |
| Offers | Decision On | 1/36 | 2.78% | The one missing date is on a `Pending` offer; 4 other pending offers have a Decision On value. |
| Offers | Decline Reason | 31/36 | 86.11% | All 5 `Declined` offers have a reason; accepted and pending offers do not. |

The missing milestone and relationship fields largely align with the observed
stage/status or absence of linked records. They are reported for transparency,
not automatically classified as errors. The 4 populated `Rejection Reason`
values outside `Rejected`/`Withdrawn` stages and the 4 pending offers with a
`Decision On` value warrant interpretation by the data owner.

## Duplicate entities and identifiers

| Check | Result | Classification |
|---|---|---|
| Candidate `Candidate ID` | 300/300 distinct | No duplicate key detected. |
| Candidate `Email` | 300/300 distinct | No duplicate email detected. |
| Candidate `Full Name` | 6 duplicate pairs; 12/300 rows (4.00%) | Possible duplicate entities; name alone is not unique. |
| Candidate `Phone` | 6 duplicate pairs; same 6 pairs as the name matches | Possible duplicate entities; all paired records have distinct emails and Candidate IDs. |
| Applications `Application ID` | 4 duplicate pairs; 8/350 rows (2.29%) | Confirmed duplicate identifier values. Pairs have different candidate/opening combinations. |
| Other observed keys | Department Code 8/8, Work Email 14/14, Req ID 24/24, Interview ID 160/160, Offer ID 36/36 distinct | No duplicate values detected in these fields. |

The Candidate matches are not confirmed duplicates: each pair has different
emails and Candidate IDs. The Application ID collisions are confirmed as
duplicate identifier values, but the records themselves are not exact copies.

## Referential integrity

All linked IDs in the checked relationships resolved to a record in the
corresponding local table. The forward and inverse link sets matched exactly:
**0 dangling links and 0 inverse-link mismatches** across the 11 relationships
below.

| Relationship checked | Links checked | Invalid target links | Inverse mismatches |
|---|---:|---:|---:|
| Applications.Candidate ↔ Candidates.Applications | 350 | 0 | 0 |
| Applications.Opening ↔ Job Openings.Applications | 350 | 0 | 0 |
| Applications.Recruiter ↔ People.Applications as Recruiter | 350 | 0 | 0 |
| Applications.Interviews ↔ Interviews.Application | 160 | 0 | 0 |
| Applications.Offers ↔ Offers.Application | 36 | 0 | 0 |
| Applications.Referred By ↔ People.Referrals Made | 27 | 0 | 0 |
| Job Openings.Department ↔ Departments.Job Openings | 24 | 0 | 0 |
| Job Openings.Hiring Manager ↔ People.Reqs as Hiring Manager | 24 | 0 | 0 |
| Job Openings.Recruiter ↔ People.Reqs as Recruiter | 24 | 0 | 0 |
| Departments.People ↔ People.Department | 14 | 0 | 0 |
| People.Interviews ↔ Interviews.Interviewer | 160 | 0 | 0 |

These are field-name-based relationship interpretations checked against the
record IDs present in the local snapshot; Airtable schema metadata was not
available to independently confirm field types.

## Invalid values and category consistency

- **Email syntax:** A basic syntax screen found 0 invalid nonblank addresses:
  Candidates 0/300 and People Work Email 0/14. This is not a full RFC or
  mailbox-deliverability test.
- **Numeric negatives:** 0 negative values among the inspected numeric fields:
  Current/Expected CTC, Notice Period Days, Years Experience, Headcount Budget,
  Headcount, Salary Band Min/Max, Interview Score, Base CTC, and Joining Bonus.
  Salary Band Min exceeded Salary Band Max in 0/24 openings.
- **Interview Score:** 142 populated scores range from 1 to 5. No scoring
  rubric was present, so the observed range is not treated as an authoritative
  allowed range.
- **Category labels:** No case- or whitespace-only variants were found in the
  inspected status, stage, source, outcome, location, employment type, role,
  round, and reason fields. An authoritative allowed-value list was unavailable,
  so unrecognized categories cannot be ruled out.
- **Observed application categories:** Stage counts are Rejected 200, Applied
  45, Screening 32, Hired 26, Interview 23, Withdrawn 14, Offer 10. Status
  counts are Closed 245 and Active 105. The 10 Offer-stage applications divide
  into 5 Active/Pending offers and 5 Closed/Declined offers; accepted offers
  map to Hired/Closed (26/26), consistent in this snapshot.
- **Offer states:** Accepted 26, Declined 5, Pending 5. All 5 declined offers
  have Decline Reason; one pending offer lacks Decision On, while four have it.

## Date quality and sequence

All **1,874 populated values** in the identified date fields parsed
successfully. No date-only or full timestamp was after the fetch snapshot.
Compared sequences and findings:

| Sequence | Compared | Inversions | Notes |
|---|---:|---:|---|
| Candidate Created On ≤ linked Application Applied On | 350 | 90 | Potential historical/import chronology issue (25.71% of linked applications). |
| Application Applied On ≤ Screened On | 279 | 0 | 71 not comparable because Screened On is absent. |
| Application Applied On ≤ First Interview On | 143 | 0 | 207 not comparable because the date is absent. |
| Application First Interview On ≤ Final Interview On | 50 | 0 | 300 not comparable because Final Interview On is absent. |
| Application Final Interview On ≤ Offered On | 36 | 0 | 314 not comparable because Offered On is absent. |
| Application Applied On ≤ Closed On | 245 | 0 | 105 active applications have no Closed On date. |
| Application Offered On ≤ Closed On | 31 | 0 | 319 not comparable; only 31 have both dates. |
| Interview Scheduled On ≤ Completed On | 142 | 4 | 3 marked Completed and 1 marked No Show have Completed On before Scheduled On. |
| Job Opening Opened On ≤ Target Close | 24 | 0 | All openings comparable. |
| Offer Offered On ≤ Decision On | 35 | 0 | One offer lacks Decision On. |
| Accepted Offer Decision On ≤ Proposed Start Date | 26 | 4 | 4 accepted offers (15.38%) have a later decision date than proposed start. |

The `Created On`/`Applied On` order may reflect backfilled applications or
delayed candidate-profile creation; this snapshot has no import history to
distinguish those cases. Likewise, offer dates may have been revised, but no
change history is included.

## Outliers and suspicious patterns

Using a Tukey-style 1.5×IQR screen as an exploratory flag (not a business rule),
the following numeric values fall outside the central distribution:

| Table / field | Flagged | Total | Percent |
|---|---:|---:|---:|
| Candidates / Current CTC | 3 | 300 | 1.00% |
| Candidates / Expected CTC | 6 | 300 | 2.00% |
| Candidates / Years Experience | 1 | 300 | 0.33% |

These values are not declared invalid without an approved salary, experience, or
notice-period range. Four candidates (4/300, 1.33%) have Expected CTC below
Current CTC; this may represent an intentional pay cut or a data issue. The
data alone cannot decide which.

## Findings table limitation

`Findings.json` contains exactly `records: []` (0/0). Because no schema metadata
or rows are available, the audit cannot determine whether the table is
intentionally unused, whether findings are stored elsewhere, or whether the
fetch returned an empty table by design. This is a material audit limitation,
not evidence that the underlying recruiting process has no findings.

## Classification summary

- **Confirmed:** 4 duplicate Application ID groups (8 records); no exact
  duplicate application rows inferred from these groups.
- **Potential issues:** 6 candidate name/phone match pairs; 90 candidate/app
  chronology inversions; 4 interview date inversions; 4 accepted-offer date
  inversions; 4 pending offers with a Decision On value; 4 Rejection Reason
  values on non-Rejected/non-Withdrawn stages; 4 Expected CTC values below
  Current CTC; IQR outliers listed above.
- **No issue detected in checks performed:** dangling or inverse relationship
  links, basic email syntax, invalid date parsing, negative values in inspected
  numeric fields, salary band min/max order, or case/whitespace category
  variants.
- **Limitations:** no Airtable schema/field-option metadata, no Findings rows,
  and no data-change/import history. Requiredness and several business rules
  remain unknown.

Detailed quantified observations are in
[data_quality_issues.csv](./data_quality_issues.csv).
