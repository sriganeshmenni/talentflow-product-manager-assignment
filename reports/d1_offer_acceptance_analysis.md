# D1 evidence analysis: offer acceptance

## Data inspected

The report uses the 36 offer records in [Offers.json](../data/raw/Offers.json).
Observed field names are `Application`, `Base CTC`, `Decision On`,
`Decline Reason`, `Joining Bonus`, `Offer ID`, `Offered On`,
`Proposed Start Date`, and `Status`. Outcome counts below use the observed
`Status` value only.

## Offer counts

| Observed Status | Offer count | Share of all 36 offers |
|---|---:|---:|
| Accepted | 26 | 72.22% |
| Declined | 5 | 13.89% |
| Pending | 5 | 13.89% |
| **Total** | **36** | **100.00%** |

No other or missing `Status` values were found.

## Acceptance rates and VP claim

**Decided-offer acceptance rate** is defined here as:

`Accepted / (Accepted + Declined) = 26 / (26 + 5) = 26 / 31 = 83.87%`

The denominator includes only offers with a final observed decision. Pending
offers are excluded because they have not been recorded as accepted or
declined; counting them as non-acceptances would treat unresolved outcomes as
declines and depress the decision-based rate.

**Accepted share of all offers in this snapshot** is:

`Accepted / Total Offers = 26 / 36 = 72.22%`

This second calculation reproduces the VP's approximately 72% claim. It is
the share accepted out of every offer record, including 5 pending offers—not
the acceptance rate among decided offers. It can change as pending offers
resolve, so the two denominators answer different questions.

## Data-quality limitations

- The snapshot has no offer cohort window or pending-age field. It is not
  possible to determine whether the 5 pending offers have had comparable time
  to resolve.
- Four of the 5 `Pending` offers have `Decision On` populated; 1 has no
  `Decision On`. If this field represents a final decision date, the four
  populated dates conflict with Pending status. Its exact business definition
  is unavailable, so the rate calculation follows `Status` and does not infer
  outcomes from dates.
- Four `Accepted` offers have `Decision On` later than `Proposed Start Date`.
  This is a chronology warning; late confirmation or date changes cannot be
  distinguished from data errors in this snapshot.
- These are snapshot rates, not a time-bounded cohort rate. No historical
  status-change log is available.

## Reproducible Python calculation

Run from the project root. This reads the raw JSON file, counts each offer
record once, and prints both denominators and rates.

```python
import json
from collections import Counter
from datetime import datetime
from pathlib import Path

offers = json.loads(
    (Path("data/raw") / "Offers.json").read_text(encoding="utf-8")
)["records"]

status_counts = Counter(
    row["fields"].get("Status", "<MISSING>")
    for row in offers
)
accepted = status_counts["Accepted"]
declined = status_counts["Declined"]
pending = status_counts["Pending"]
decided = accepted + declined
total_offers = len(offers)

missing_decision_by_status = Counter(
    row["fields"].get("Status", "<MISSING>")
    for row in offers
    if not row["fields"].get("Decision On")
)

def parse_datetime(value):
    if not isinstance(value, str):
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None

decision_after_start_by_status = Counter()
for row in offers:
    fields = row["fields"]
    decision = parse_datetime(fields.get("Decision On"))
    proposed_start = parse_datetime(fields.get("Proposed Start Date"))
    if decision and proposed_start and decision > proposed_start:
        decision_after_start_by_status[fields.get("Status", "<MISSING>")] += 1

print({
    "total_offers": total_offers,
    "status_counts": dict(status_counts),
    "decided_denominator": decided,
    "acceptance_rate_decided_pct": round(100 * accepted / decided, 2),
    "all_offers_denominator": total_offers,
    "accepted_share_all_offers_pct": round(100 * accepted / total_offers, 2),
    "missing_decision_by_status": dict(missing_decision_by_status),
    "decision_after_proposed_start_by_status": dict(decision_after_start_by_status),
})
```

**Verified output:** 36 total; 26 Accepted, 5 Declined, 5 Pending; decided-only
acceptance **83.87%**; accepted share of all offers **72.22%**; one Pending offer
is missing `Decision On`; four Accepted offers have `Decision On` after
`Proposed Start Date`. No offer recommendations are made.
