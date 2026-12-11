# D5 — Executive memo

**To:** Acme VP People and TalentFlow product leadership  
**Subject:** Q3 recruiting roadmap — six engineer-weeks

## Decision

Commit **6.0 engineer-weeks** to three focused builds: make offer acceptance
reporting board-ready, instrument one job-board integration with
application-level source attribution, and add safeguards for application
identifiers and chronology. This addresses the VP's requests without claiming
that either integration or reporting changes will increase hires or offer
acceptance.

## What the data says

- **Job boards:** They are the largest observed source by volume
  (191/300 candidates; 236/350 applications). Their 7/26 Hired applications
  (26.92%) are tied with Referral, not a wide-margin lead. At the distinct
  candidate level, Job Board has 7/24 hires (29.17%), ahead of the next
  sources at 5. The 26.9% claim is reproducible only as application-level
  share of hires. Applications lack their own `Source`; attribution is
  inherited from the candidate and may not describe each application.
- **Offer acceptance:** 26 Accepted, 5 Declined, 5 Pending. The
  decision-based rate is **26/31 = 83.87%**. The VP's approximately 72% is
  **26/36 = 72.22%**, accepted offers divided by all offers. Pending offers
  are unresolved and should be excluded from the standard rate and reported
  separately.

## Q3 builds

| Priority | Build | Allocation |
|---:|---|---:|
| 1 | Offer acceptance reporting and pending-offer visibility | 2.0 weeks |
| 2 | One-board integration with application-level source attribution | 2.5 weeks |
| 3 | Application identifier and date-quality safeguards | 1.5 weeks |
| **Total** |  | **6.0 weeks** |

These are planning estimates, not engineering-validated commitments; the
one-board estimate assumes a selected vendor with an accessible integration
path. The source data contains four duplicated `Application ID` pairs
representing distinct applications, so use record IDs and do not merge on the
business ID.

## Not building now

1. A multi-board integration suite: no specific board is identified, and
   application volume does not prove incremental hires.
2. An interview workflow overhaul: no interview-specific customer pain is
   documented; four date inversions alone do not establish a redesign need.
3. A broad lifecycle dashboard or automated cleanup/merge program: 90
   candidate/application date inversions may reflect imports, and missing
   milestones can be stage-dependent. Start with reviewable safeguards.

## Success measures and open risks

Track decided-offer acceptance by decision date as Accepted/(Accepted +
Declined), with numerator, denominator, pending count and pending age shown.
Measure application-level source coverage and connector health, then compare
source-specific application and hire cohorts without claiming causation.
Monitor new identifier collisions and date-quality warnings without silently
merging or rewriting records.

Before delivery, confirm the board/vendor and source taxonomy, the meaning of
`Decision On` and Pending statuses, reporting timezone/cohort rules, and access
to status history. Four Pending offers have `Decision On`; four Accepted
offers have `Decision On` after `Proposed Start Date`. The snapshot has no
historical trend, target, or detailed customer workflow research, and the
Findings table is empty. Treat the proposed measures and estimates
accordingly.
