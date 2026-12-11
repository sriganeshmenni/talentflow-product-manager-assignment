# D2 — TalentFlow Q3 roadmap

## Decision

Fund three narrowly scoped builds in priority order, using **exactly 6.0
engineer-weeks**. Estimates are planning assumptions, not measured facts; they
include implementation and focused validation, but assume no major vendor or
data migration work.

| Priority | Build | Estimate |
|---:|---|---:|
| 1 | Offer acceptance reporting and pending-offer visibility | 2.0 engineer-weeks |
| 2 | One-board integration with application-level source attribution | 2.5 engineer-weeks |
| 3 | Application identifier and date-quality safeguards | 1.5 engineer-weeks |
| **Total** |  | **6.0 engineer-weeks** |

This sequence first makes the board-facing offer number interpretable, then
addresses the explicit job-board request without treating volume as proof of
incremental hires, and adds low-scope safeguards against known record-quality
risks. The offer and hiring rates cited below are snapshot evidence, not
time-based performance trends.

## Builds

### Priority 1 — Offer acceptance reporting and pending-offer visibility

**Customer/stakeholder problem.** The VP says offer acceptance is around 72%,
the board is asking about it, and wants the number to move. The current
snapshot's 72.22% is accepted offers divided by all offers, not the
decision-based acceptance rate.

**Evidence.** D1 reports 36 offers: 26 Accepted, 5 Declined, and 5 Pending.
Accepted/(Accepted + Declined) is **26/31 = 83.87%**; Accepted/All Offers is
**26/36 = 72.22%**. D4 found `Decision On` on 4 of the 5 Pending offers, while
one Pending offer has no decision date. Thus, status/date consistency needs to
be visible, not silently inferred.

**Proposed MVP scope.**

- Add a board-ready offer summary with the decided-offer acceptance rate:
  Accepted / (Accepted + Declined), using observed `Status`.
- Show Pending separately, including count and age since `Offered On`; never
  classify Pending as Declined or include it in the decided denominator.
- Flag, rather than infer an outcome from, Pending offers with `Decision On`
  and other status/date inconsistencies.
- Display the reporting window and counts alongside the percentage. Use the
  final-decision date for decided offers; label the existing 36-offer
  calculation as a snapshot until a comparable cohort is available.

**Estimate — 2.0 engineer-weeks (planning assumption).** One existing offer
data source and a basic dashboard component; no new offer workflow or external
integration.

**Expected outcome and measurement.** The board and recruiting team can
distinguish decided acceptance from all-offer accepted share and see unresolved
offers without treating them as failures. Measure dashboard usage, decided
offer count, decided-offer acceptance rate by decision-date cohort, pending
count/age, and the count of status/date conflicts. The current snapshot
baselines are 83.87% decided-only and 72.22% all-offer share; no target or
historical trend is present in the evidence, so none is asserted.

**Risks, assumptions, and dependencies.** Assumes `Status` is the outcome
source of truth and `Decision On` is intended to date final decisions; D4's
four Pending records with decision dates make that assumption uncertain.
Confirm field semantics with the data owner before cohort reporting. No
historical change log or pending-age benchmark is available, so the snapshot
cannot establish a trend or explain how to increase acceptance.

### Priority 2 — One-board integration with application-level source attribution

**Customer/stakeholder problem.** The VP explicitly asks to bring job-board
integration work forward, claiming job boards are the largest hiring channel
by a wide margin and account for 26.9% of hires. The integration request is
real; the claimed hiring advantage is not established by this snapshot.

**Evidence.** D1 found Job Board accounts for **191/300 candidates (63.67%)**
and **236/350 applications (67.43%)**. It has **7/26 Hired applications
(26.92%)**, tied with Referral at 7; at candidate level it has **7/24 hired
candidates (29.17%)**. The 26.9% claim is reproducible only as application-
level share of Hired records and does not make Job Board the unique leader.
Applications has no observed `Source` field: D1 attributed each application
through its linked candidate's source, which may not represent the source of
that particular application.

**Proposed MVP scope.**

- Build a thin connector for **one** job board, selected based on the
  customer's existing vendor and access; do not build a multi-board platform.
- Capture source on each application at intake and preserve it as
  application-level attribution, separately from candidate-level `Source`.
- Report application volume and Hired application counts by captured source;
  keep `LinkedIn` distinct unless the customer approves a channel taxonomy.
- Use the source system's stable record identifier for deduplication; do not
  merge applications based on `Application ID`.

**Estimate — 2.5 engineer-weeks (planning assumption).** Assumes one board
with a documented API or supported integration path, existing authentication
and deployment patterns, and no complex historical backfill.

**Expected outcome and measurement.** New applications from the connected
board have explicit, auditable source attribution, and the VP can compare
application volume with hires using consistent application-level definitions.
Measure connector success/failure, share of new applications with a recorded
source, application and Hired-record counts by source, and subsequent
decision-date or hire cohorts. Existing records do not have application-level
source, so no historical source-coverage baseline or causal lift can be claimed.

**Risks, assumptions, and dependencies.** The pack does not name a job board,
describe an integration workflow, or establish that a connector will increase
hires. Vendor selection and API/access validation are prerequisites; if no
single board can be selected or safely connected, rescope before committing
this estimate. A large application share is not proof of incremental hires,
and source taxonomy/attribution rules need customer agreement.

### Priority 3 — Application identifier and date-quality safeguards

**Customer/stakeholder problem.** No direct customer complaint about data
quality is documented, but the roadmap depends on application counts and
linkage being trustworthy. The observed business identifier is not unique, and
some application/candidate dates are chronologically inconsistent.

**Evidence.** D4 found **4 duplicated `Application ID` pairs affecting 8/350
records (2.29%)**. Each pair is a different candidate/opening combination;
none of those records is Hired. D1 therefore counted using Airtable record IDs.
D4 also found **90/350 applications (25.71%)** where candidate `Created On`
is later than application `Applied On`. This may reflect import/backfill
behavior, not necessarily incorrect data. Across 11 checked relationships,
D4 found zero dangling links and zero inverse-link mismatches.

**Proposed MVP scope.**

- Treat Airtable/application record ID as the canonical technical identity;
  never collapse records solely because `Application ID` matches.
- Add a collision warning/report for duplicate business IDs and a guard against
  silently overwriting or merging distinct application records.
- Add a non-blocking chronology warning for candidate-created/application-date
  inversions, retaining the original values and allowing review.
- Do not auto-correct existing records or merge suspected duplicates.

**Estimate — 1.5 engineer-weeks (planning assumption).** Assumes the system
already has access to stable record IDs and can add validation/reporting
without a broad migration.

**Expected outcome and measurement.** Application counts and joins avoid
conflating distinct records, and suspicious chronology is visible for review
without blocking legitimate imports. Measure new duplicate `Application ID`
collisions, prevented silent overwrites/merges, and date-warning counts and
resolution. The snapshot baseline is 4 duplicate-ID groups and 90 chronology
inversions; their cause is unknown, so the historical flags are not treated as
confirmed errors.

**Risks, assumptions, and dependencies.** Confirm which system owns
`Application ID` generation and whether imported/backfilled applications are
expected. Warnings must not reject valid historical data. Existing duplicate
values should remain intact pending owner review; no destructive cleanup is
included.

## Three things not to build now

1. **A multi-board integration suite or broad job-board marketplace.** The VP
   asked to accelerate integration, but the data does not identify a specific
   board or prove integration will increase hiring. Job Board is largest by
   application volume (236/350), yet tied with Referral for Hired applications
   (7 each). Validate one vendor and capture per-application source first.
2. **An interview workflow overhaul or automated scheduling/scoring system.**
   No interview-specific customer pain or scoring rubric is provided. D4 found
   4 date inversions among 142 comparable interviews, while 18 missing
   completion/evaluation sets align with non-completed outcomes. These findings
   warrant monitoring, not a workflow redesign on this evidence.
3. **A broad application-lifecycle dashboard or automated data-cleanup/merge
   program.** The 90 candidate/application chronology inversions may reflect
   imports, and missing milestones are often stage-dependent; no lifecycle
   requirement or schema rules are available. The four repeated application
   identifiers refer to distinct applications, so automatic merging would be
   unsafe. Start with the narrow safeguards above.

## Assumptions and confidence

- **Evidence confidence:** high for the counts and arithmetic reported in D1
  and D4; moderate-to-low for interpreting source attribution, date anomalies,
  or status semantics because schema metadata, event history, and Findings
  records are unavailable.
- **Estimate confidence:** low-to-moderate. Engineer-week values are scoped
  planning estimates, not estimates supplied by engineering or validated
  against a named vendor API.
- **Customer evidence:** the assignment records the VP's two asks but provides
  no detailed user research, measurable offer-acceptance target, selected job
  board, or proof that any feature causes more hires or accepted offers.
- **Scope control:** the three estimates sum to exactly **6.0
  engineer-weeks**. Any vendor, migration, or workflow expansion requires
  reducing scope or replanning rather than silently exceeding the allocation.
