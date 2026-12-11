# D3 — Offer acceptance metric specification

## Metric and purpose

**Canonical metric:** Decided-offer acceptance rate (DOAR).

**Purpose:** Report what share of offers with a recorded final decision were
accepted. It is the board-facing acceptance measure; unresolved offers remain
visible but are not treated as declines.

**Status:** The formula below is the proposed product definition. The counts
and field values in the worked example are confirmed in the current snapshot.
The assignment data does not establish historical business rules, targets, or
reporting cadence.

## Canonical definition

For a selected decision-date window and an as-of refresh:

`DOAR = Accepted offers / (Accepted offers + Declined offers)`

- **Unit of analysis:** one distinct offer record, identified technically by
  Airtable record ID. Count a record at most once in a refresh.
- **Numerator:** records whose current `Status` is exactly `Accepted` and
  whose valid `Decision On` falls inside the selected decision-date window.
- **Denominator:** records whose current `Status` is exactly `Accepted` or
  `Declined` and whose valid `Decision On` falls inside that same window.
- **Pending:** exclude `Pending` from both numerator and denominator. Show
  pending count and age separately. Never treat pending as declined.
- **Zero denominator:** display `N/A — no decided offers in this period`, not
  0%.
- **Rounding:** calculate from integer counts; display to two decimal places.

Use the half-open interval `[start, end)` for the reporting window. Normalize
timestamps to UTC. The Airtable base timezone and handling of date-only values
must be confirmed; if the reporting timezone is not configured, flag affected
dates and withhold the time-windowed rate rather than silently assigning a
timezone.

## Decision date versus offer-issued date

The canonical cohort date is `Decision On`: the metric answers, “Of the offers
whose recorded decisions occurred in this period, what share were accepted?”
It does **not** answer how offers issued in that period eventually performed.

`Offered On` defines an **offers-issued** window. An issued-offer view may
show offers issued, their current statuses, pending count and pending age as of
the refresh. Offers issued near the end of the window may not yet have had time
to resolve, so that view is not the canonical acceptance-rate cohort. Any
eventual-outcome analysis by issue date needs a defined maturity window and
historical status changes; neither is established by the current snapshot.

## As-of date and refresh

- **As-of timestamp:** time the latest complete source sync finishes,
  recorded and displayed in UTC. The metric reflects statuses observed at
  that instant, not necessarily every status change that occurred during the
  period.
- **Proposed refresh frequency:** daily after a successful complete sync.
  This is a product proposal, not an existing system behavior. If a sync
  fails or is incomplete, retain the last complete result and visibly label
  its as-of timestamp as stale.
- **Pending age:** for each currently Pending offer, calculate elapsed time
  from `Offered On` to the as-of timestamp. Show pending count and age
  distribution (including oldest age); if `Offered On` is missing or invalid,
  show age as unavailable and flag the record. Do not infer pending status or
  outcome from age.

## Missing and conflicting data

`Status` is the **provisional outcome source** because D1 counted outcomes
from observed status values. Dates must not be used to infer Accepted,
Declined, or Pending.

- Accepted/Declined with missing or invalid `Decision On`: include in an
  unwindowed status snapshot if shown, but exclude from the decision-date
  cohort; display a missing/invalid decision-date count.
- Pending with populated `Decision On`: keep it Pending and out of the
  numerator and denominator; flag the status/date conflict for review.
- A `Decision On` after `Proposed Start Date` is a chronology warning, not
  evidence that the offer was accepted late or that either date is wrong.
- A status not in the agreed outcome set, or a missing `Status`, is excluded
  from the canonical numerator and denominator and shown as an unresolved
  status count. Do not map it to Declined.
- Pending offers with a valid decision date remain excluded until their
  current status becomes Accepted or Declined.

## Edge-case rules (proposed; confirm with data owner)

| Case | Proposed treatment |
|---|---|
| Duplicate ingestion of the same Airtable record ID | Count once; retain the latest complete source version and flag duplicate ingestion. |
| Distinct records with the same `Offer ID` | Do not merge automatically. Flag the collision and use record ID as technical identity until the owner confirms the business key. D4 observed 36/36 distinct `Offer ID` values in this snapshot. |
| Withdrawn or cancelled offer status | Not observed in the snapshot. Exclude from the canonical numerator and denominator and report separately until the owner defines whether either is a decided outcome. |
| Reopened offer | Use the current status as of refresh; if current status is Pending, exclude and flag as reopened/ambiguous when history is available. The snapshot has no status history, so a reopened event cannot be reliably detected. |
| Changed decision | Use the current Accepted/Declined status for the current as-of view. A historical decision-date cohort cannot be restated reliably without status-change history; flag this limitation rather than assuming the current `Decision On` records the change. |
| Multiple offers linked to one application | Count each distinct offer record separately. Do not deduplicate offers by application. If a separate application-level measure is later needed, define it independently. |
| Missing or malformed dates | Exclude from the time-windowed cohort, show in a data-quality count, and never substitute `Offered On` or `Proposed Start Date` for `Decision On`. |

## Dashboard display

For the selected decision-date window, show:

- **Decided-offer acceptance:** `Accepted / (Accepted + Declined)`, as a
  percentage.
- **Numerator and denominator:** for example, `26 / 31 decided offers`.
- **Pending:** count as of refresh, separate from the rate, plus age from
  `Offered On` (oldest and distribution; unavailable when the date is invalid
  or absent).
- **Data exceptions:** counts of missing/invalid `Decision On`, Pending with
  `Decision On`, unknown statuses, and other relevant date conflicts.
- **Context:** reporting window, UTC as-of timestamp, sync freshness, and the
  distinction between decision-date and offer-issued cohorts.

Do not present `Accepted / Total Offers` as the canonical acceptance rate. It
may be shown as an explicitly labelled **accepted share of all offers** for
comparison, with Pending count visible.

## Worked example — current snapshot

**Confirmed snapshot:** 36 offer records: 26 Accepted, 5 Declined, 5 Pending.

- **Canonical decided-offer rate:** `26 / (26 + 5) = 26 / 31 = 83.87%`.
- **Accepted share of all offers (not the canonical rate):**
  `26 / 36 = 72.22%`.
- **Pending:** 5 offers, excluded from the canonical denominator. D4 found
  `Decision On` populated on 4 Pending offers and missing on 1. No pending-age
  distribution has been calculated in the existing analysis; do not imply
  these offers are equally aged or declined.

The 72.22% reproduces the VP's approximately 72% only when pending offers are
included in the all-offer denominator. The 83.87% is the decision-based rate.

## Data limitations and owner questions

The current data has `Status`, `Decision On`, `Offered On`, and
`Proposed Start Date`, but no status-change history or established cohort
window. Four Pending offers have `Decision On`; four Accepted offers have
`Decision On` after `Proposed Start Date`. Dates alone cannot resolve these
conflicts. The snapshot has 26 Accepted, 5 Declined, and 5 Pending offers; it
does not establish a trend or target.

Confirm with the data owner:

1. Is `Status` authoritative for current outcome, and what transitions count
   as a final decision?
2. What does `Decision On` mean, and why is it populated for Pending offers?
3. What reporting timezone, date-only interpretation, cohort window, and
   refresh schedule should the product use?
4. Can status-change history identify reopened or changed decisions and
   support stable historical cohorts?
5. Are Withdrawn/Cancelled statuses valid, and should they ever enter a
   decision-rate denominator?
6. Can an application have multiple offers, and should each count as a
   separate offer decision? This spec treats each distinct offer record
   separately.
