# Decision paper: close the retention and deletion gap in the reporting mart

**Status:** Draft for decision | **Data:** Synthetic, reporting date 31 December 2026 | **Rules:** Illustrative, not legal advice

## Problem
The monthly reporting snapshot copies investor name and email into `reports_mart` for every investor, including investors whose relationship has ended. Nothing deletes those copies when the source record reaches the end of its retention period.

## What the analysis found
- 16 of 50 investors have an ended relationship. 12 of them are past the 5-year AML retention point (`sql/01`).
- Those 12 investors still have personal data in 576 reporting mart rows, 48 each, covering 2023-01 to 2026-12 (`sql/02`).
- For 10 of the 16 ended investors, the bookkeeping clock runs 5 to 349 days longer than the AML clock (`sql/03`). In that window the identity data is due for deletion while the linked transaction records must still be kept.

## Options
| Option | What it means | Main risk |
|---|---|---|
| A. Delete at source, rebuild the mart | Purge overdue investor rows, then reload the mart without them | Transaction records lose their investor link while still required |
| B. Delete personal data, keep a pseudonymous key | Replace name, email and national ID with a key, keep transactions | Needs a decision on what counts as sufficiently anonymised |
| C. Do nothing | Keep copies until the next platform migration | Continued breach of storage limitation; the gap grows monthly |

## Recommendation
Option B, delivered as a scheduled deletion job with a monthly report to the data owner. It closes the gap without breaking the bookkeeping record.

## Decisions needed
1. Compliance confirms the two retention rules and how the overlap window is treated.
2. The data owner for `reports_mart` is named.
3. Data Platform confirms the mart can be rebuilt without ended investors.

## Effort and benefit
Effort is to be sized with Data Platform; no estimate is made here. Benefit: no personal data kept past its retention point, and a repeatable evidence trail for audit.
