# Fund data retention analysis

A small analysis of retention and deletion gaps in a **synthetic** fund administration data warehouse. It shows how a business analyst can go from SQL findings to a decision paper, testable requirements and controls. All people, amounts and dates are invented, and the retention rules are simplified illustrations, not legal advice.

## The question
Which investor personal data has passed its retention period, where does it still sit downstream, and where do two retention rules conflict?

## Findings (reporting date 31 December 2026)
| Finding | Result |
|---|---|
| Investors with an ended relationship | 16 of 50 |
| Past the 5-year AML retention point | 12 |
| Mart rows still holding their name and email | 576 (48 per investor) |
| Ended investors where the bookkeeping clock is later than the AML clock | 10, with windows of 5 to 349 days |

The rules are modelled on the Danish AML Act section 30 (personal data deleted 5 years after the relationship ends) and the Bookkeeping Act (accounting records kept 5 years from the end of the fiscal year).

## Run it
```
python data/build_db.py
python run_queries.py
```
Python 3 with the standard library is enough.

## Contents
- `data/build_db.py`: builds the synthetic SQLite warehouse (investors, transactions, reporting mart, retention rules, lineage).
- `sql/`: three documented queries, one per question above.
- `run_queries.py`: runs the queries and prints the results.
- `docs/one_pager.md`: decision paper with options and recommendation.
- `docs/requirements.md`: business requirements, Given/When/Then acceptance criteria, control matrix, test cases, assumptions.

## Limits
Synthetic data, one reporting mart and two simplified rules. Backups, legal holds, system-specific implementation and platform migration are discussed in the requirements as risks but are not modelled.
