# D2 problem and evidence inventory

## Scope and evidence status

The requested filename `CANDIDATE_PACK_PM.md.pdf` is not present in the project
root. The root does contain `CANDIDATE_PACK_PM.md.docx`; its assignment text
was inspected and is the source for the explicit asks below. The source
contains a stakeholder request, but no detailed end-user workflow complaints
or customer interview findings.

Reviewed evidence:

- All eight cached tables in `data/raw/`, inspected for record counts, observed
  field names, relevant categories, links, and previously audited quality
  signals.
- [D1 channel analysis](./d1_channel_analysis.md) and
  [D1 offer acceptance analysis](./d1_offer_acceptance_analysis.md).
- [D4 data quality audit](./data_quality_audit.md) and
  [D4 issues register](./data_quality_issues.csv).

The prior D1/D4 calculations are reused below; no product metrics were
recalculated for this inventory. Facts, interpretations, and hypotheses are
labelled separately. The opportunities are unranked and are not
recommendations.

## A. Customer problems and explicit assignment asks

| Item | What is explicitly known | Evidence status |
|---|---|---|
| Job-board hiring and integration | Acme's VP People says job boards are the biggest channel “by a wide margin,” claims they bring in 26.9% of hires, and asks to bring job-board integration work forward. | **Explicit stakeholder claim and request.** The numbers are checked in D1; the requested integration's scope and intended users are not specified. |
| Offer acceptance | The VP says offer acceptance is around 72%, notes the board is asking about it, and says “I need that number moving.” | **Explicit stakeholder concern and desired outcome.** The metric has two plausible denominators in D1; no timeframe, target, or intervention is specified. |
| Customer/user workflow pain points | The pack does not provide specific recruiter, candidate, or hiring-manager complaints, workflow breakdowns, or feature requests beyond the VP's two asks. | **Not stated in the source; do not infer.** |
| Assignment's roadmap task | Decide what to do with six engineer-weeks; specify three things to build in order with rough sizes and supporting numbers, and three things not to build with reasons. | **Explicit assignment requirement**, not validated customer demand. No ranking or sizing is done here. |
| Assignment's measurement and evidence tasks | Define offer acceptance precisely (numerator, denominator, edge cases, time window, ambiguous dashboard state); audit data trustworthiness; provide a one-page memo and a findings table. | **Explicit assignment requirements**, not feature requests. |
| Customer evidence in the Findings table | The snapshot contains zero Findings records and exposes no observed fields for that table. | **No customer findings available in this snapshot.** The reason is unknown. |

The VP's two asks are the only explicit customer-side priorities in the pack.
They are stakeholder requests, not evidence of a broader user problem or a
validated solution. The opportunity statements in section D distinguish those
requests from hypotheses derived from the data.

## B. Findings table

| Table | Snapshot records | Observed fields | Conclusion |
|---|---:|---|---|
| Findings | 0 | None; there are no records from which to observe field keys. | No customer findings are available in this snapshot. The table may be unused, empty by design, or populated elsewhere; the available evidence cannot distinguish these possibilities. |

`fetch_summary.json` records `schema_discovered: false`, so Airtable field
definitions/options are also unavailable. An empty table is not evidence that
customers have no problems.

## C. Evidence inventory

The snapshot contains 892 records across the seven nonempty tables. The counts
and field names below come from the cached records; interpretations and
limitations are distinguished from those facts.

| Table | Records and observed relevant fields | Evidence and interpretation |
|---|---|---|
| Candidates | 300; `Candidate ID`, `Full Name`, `Email`, `Phone`, `Source`, `Applications`, `Created On`, `Notes`, `Current CTC`, `Expected CTC`, `Years Experience`, `Notice Period Days` | **Fact:** all 300 have a nonblank `Source`; six name/phone match pairs are possible duplicates, not confirmed duplicates. `Notes` is absent on 63/300 (21%); whether it is required is unknown. |
| Applications | 350; `Application ID`, `Candidate`, `Opening`, `Recruiter`, `Stage`, `Status`, `Applied On`, `Screened On`, `First Interview On`, `Final Interview On`, `Offered On`, `Closed On`, `Rejection Reason`, `Interviews`, `Offers`, `Referred By` | **Fact:** 26 records have `Stage=Hired`; stages and statuses are detailed in D1/D4. Four pairs of distinct records share `Application ID`; all are Job Board applications and none is marked Hired. There is no application-level `Source` field; D1 attributes applications through the linked candidate's `Source`. |
| Interviews | 160; `Interview ID`, `Application`, `Interviewer`, `Round`, `Scheduled On`, `Completed On`, `Outcome`, `Recommendation`, `Feedback`, `Score` | **Fact:** outcomes are Completed 138, No Show 10, Rescheduled 5, Cancelled 7. D4 found four `Completed On` dates before `Scheduled On`; 18 records omit `Completed On`, `Feedback`, `Recommendation`, and `Score` together, aligned with non-completed outcomes. |
| Offers | 36; `Offer ID`, `Application`, `Offered On`, `Status`, `Decision On`, `Decline Reason`, `Proposed Start Date`, `Base CTC`, `Joining Bonus` | **Fact:** Accepted 26, Declined 5, Pending 5. D1 reports 83.87% acceptance among decided offers and 72.22% accepted out of all offers. D4 found four Pending offers with `Decision On`, one Pending offer without it, and four Accepted offers with `Decision On` after `Proposed Start Date`. |
| Job Openings | 24; `Req ID`, `Title`, `Department`, `Hiring Manager`, `Recruiter`, `Location`, `Employment Type`, `Level`, `Headcount`, `Salary Band Min`, `Salary Band Max`, `Status`, `Opened On`, `Target Close`, `Applications` | **Fact:** statuses are Open 11, Filled 8, Cancelled 2, On Hold 3. Department and people links were valid in the D4 checks. These fields can describe openings and their pipeline links; no customer issue with this workflow is stated in available evidence. |
| People | 14; `Full Name`, `Work Email`, `Role`, `Department`, `Joined On`, `Applications as Recruiter`, `Interviews`, `Referrals Made`, `Reqs as Hiring Manager`, `Reqs as Recruiter` | **Fact:** these records connect staff, recruiting activity, and referrals. D4 found the checked links resolve and inverse links agree. No stated user complaint about recruiter workload or ownership is available. |
| Departments | 8; `Code`, `Name`, `Location`, `Headcount Budget`, `People`, `Job Openings` | **Fact:** department records link to people and openings in the snapshot; D4 found these checked links valid and reciprocal. No explicit department-planning pain point is available. |
| Findings | 0; no observed field keys | **Limitation:** no customer feedback or finding records to corroborate product problems. Schema discovery failure prevents checking whether fields exist when the table is empty. |

### D1/D4 evidence that may affect later decisions

- D1: `Job Board` accounts for 191/300 candidates and 236/350 applications.
  It has 7/26 Hired application records (26.92%), tied with Referral at 7.
  At the distinct-candidate level Job Board has 7/24 hires (29.17%). LinkedIn is
  a separate source category; no taxonomy says whether to group it with job
  boards.
- D1: 26/31 decided offers are Accepted (83.87%); 26/36 total offers are
  Accepted (72.22%). The five Pending offers have no age/cohort context.
- D4: four duplicated `Application ID` pairs are different candidate/opening
  pairs. Deduplicating on that field would discard valid distinct application
  records; Airtable record IDs were used in D1.
- D4: 90/350 linked applications have candidate `Created On` after
  `Applied On`; this could reflect imports or delayed profile creation.
- D4: six candidate pairs share normalized `Full Name` and `Phone`, but have
  distinct candidate IDs and emails; identity duplication is possible, not
  confirmed.
- D4: all 11 checked relationship pairs had zero dangling links or inverse
  mismatches. No source value was missing for candidates, and every application
  had one valid candidate link.

## Data limitations relevant to product decisions

1. **Limited customer context:** the root DOCX states the VP's two asks but
   provides no detailed end-user pain points, workflow research, target
   acceptance rate, or success timeframe.
2. **No customer findings:** `Findings` has zero rows, so there are no observed
   customer statements in this snapshot.
3. **No Airtable schema metadata:** requiredness, field types/options, and
   authoritative category definitions cannot be checked.
4. **Snapshot only:** no change history, event cohort window, or pending-offer
   age is available; current statuses may not represent historical decisions.
5. **Attribution proxy:** applications have no observed `Source` field;
   candidate `Source` is carried to every linked application and may not encode
   source per application or source-attribution rules.
6. **Identifier quality:** repeated `Application ID` values and possible
   candidate duplicates can affect joins and counts if business IDs are used
   without validation.
7. **Conditional data:** many absent interview/application milestone fields
   align with stages or outcomes, but the schema and business rules needed to
   declare them required are unavailable.

## D. Unranked opportunity hypotheses for later validation

These are possible areas implied by the assignment's analysis requests and
observed data—not validated customer requirements. “Expected outcome” is a
hypothesis, not a measured benefit.

| Potential opportunity | Customer problem | Available evidence | Hypothesized user/business outcome | Major uncertainty |
|---|---|---|---|---|
| Job-board integration and channel attribution | **Explicit request:** the VP asks to bring job-board integration work forward, based on the claim that job boards are the biggest channel and account for 26.9% of hires. | Candidate `Source` exists; Applications lacks `Source`; D1 shows Job Board is largest by application volume (236/350) but tied with Referral for Hired applications (7/26, 26.92%). | **Interpretation:** integration may aim to improve job-board hiring contribution; the pack does not state a specific workflow or measurable target. Attribution reporting could distinguish application volume from hires. | Source is candidate-level, LinkedIn is a separate category, and there is no integration usage, conversion lift, user workflow, or causal evidence that integration would increase hires. |
| Offer acceptance measurement and improvement | **Explicit request:** the VP says the board is asking about the approximately 72% rate and wants it to move. | Offers has `Status`, `Decision On`, `Offered On`, `Proposed Start Date`; 26 Accepted, 5 Declined, 5 Pending. D1: 83.87% among decided offers; 72.22% of all offers. D4 notes 4 Pending offers with `Decision On` and 4 Accepted offers with `Decision On` after `Proposed Start Date`. | **Interpretation:** a precise, trusted measure is needed for board reporting; improving acceptance is desired, but no target or intervention is specified. | No pending-offer age/cohort context, historical trend, stated decision window, target, or causal evidence identifies how a feature could move the rate. |
| Application lifecycle milestone visibility | **Not explicitly stated. Hypothesis:** users may need trustworthy stage and milestone records. | Applications has `Stage`, `Status`, and milestone dates; D4 found 90 candidate-created/application-date inversions and 4 rejection reasons outside terminal stages. | Users could interpret application progression and time sequences more consistently. | Some omissions are stage-conditional; import history and required-stage rules are unavailable. |
| Interview scheduling and outcome record consistency | **Not explicitly stated. Hypothesis:** users may need consistent interview scheduling and completion records. | Interviews has 160 records and outcome/date fields; D4 found 4 schedule/completion date inversions; 18 non-completed interviews lack all four completion/evaluation fields. | Users could distinguish completed, cancelled, rescheduled, and no-show events in reporting. | No customer complaint or scoring rubric; the missing fields align with non-completed outcomes and may be expected. |
| Candidate/application identity quality | **Not explicitly stated. Hypothesis:** operators may need to identify collisions or possible duplicate profiles. | Four duplicate `Application ID` pairs (all non-hired Job Board records) and six possible candidate name/phone pairs; candidate email and candidate IDs are distinct within pairs. | Counts and record linkage could be less vulnerable to accidental merging or duplicate profiles. | Candidate matches are not confirmed duplicates; duplicate Application IDs are distinct applications, not duplicate rows. |
| Opening and department pipeline visibility | **Not explicitly stated. Hypothesis:** hiring stakeholders may need a current view of openings by status, department, owner, or headcount. | 24 Job Openings, 8 Departments; observed status, department, recruiter, hiring manager, and headcount fields; checked links are valid. | Stakeholders could view opening ownership and status consistently. | No stated planning pain point, user workflow, or outcome measure; snapshot alone does not establish a need. |
| Customer problem capture / Findings usage | **Not explicitly stated. Hypothesis only:** the source of customer findings may need clarification if this table was intended for feedback. | Findings contains 0 records and no observed fields. | If customer findings are expected here, a verified source could make user evidence available for later decisions. | The table may be intentionally empty or findings may live elsewhere; no basis to propose a feature from emptiness alone. |

No opportunity is ranked, selected, or assigned engineering effort. The
source explicitly establishes the VP's two priorities, but does not provide
enough user research to treat the proposed workflows or solutions as validated
demand.
