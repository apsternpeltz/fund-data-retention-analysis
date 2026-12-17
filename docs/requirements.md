# Business requirements and acceptance criteria

Scope: retention and deletion of investor personal data in the synthetic fund warehouse. Rules R1 to R3 are in `retention_rules` and are illustrative.

## Requirements
| ID | Requirement | Priority |
|---|---|---|
| BR-01 | The warehouse identifies investors whose personal data has passed its retention period, using the period held in `retention_rules`. | Must |
| BR-02 | Deletion of an investor's personal data also removes it from all downstream copies listed in `data_lineage`. | Must |
| BR-03 | Where the AML and bookkeeping clocks differ, transaction records are kept and the investor link is pseudonymised until the later date. | Must |
| BR-04 | Every deletion run is logged with date, rule, number of records and approver. | Must |
| BR-05 | New downstream copies of personal data cannot go live without an entry in `data_lineage` and a named owner. | Should |

## Acceptance criteria
**BR-01**
- Given an investor whose relationship ended more than 5 years before the reporting date, when the retention check runs, then the investor appears in the overdue list with the due date.
- Given an investor whose relationship is still active, when the check runs, then the investor is never listed.

**BR-02**
- Given an overdue investor with rows in `reports_mart`, when the deletion job completes, then no `reports_mart` row holds that investor's name or email.
- Given a new load of the mart, when it runs after deletion, then it does not recreate rows for the deleted investor.

**BR-03**
- Given an investor past the AML date but before the bookkeeping date, when deletion runs, then name, email and national ID are replaced by a key and the transaction records remain.
- Given the bookkeeping date has passed, when the next run executes, then the transaction records are deleted or anonymised.

**BR-04**
- Given a deletion run, when it finishes, then the log shows run date, rule ID, record count per table and the approver.

**BR-05**
- Given a request to add a table that copies personal data, when it is reviewed, then it is rejected unless lineage and owner are recorded.

## Control matrix
| Control | Objective | Owner | Frequency | Evidence |
|---|---|---|---|---|
| Retention check | Find data past its retention period | Data owner | Monthly | Overdue list (sql/01) |
| Downstream completeness | Confirm no copies remain after deletion | Reporting team | After each run | Query result (sql/02), expected 0 rows |
| Deletion approval | A person approves each run | Compliance | Each run | Signed-off deletion log |
| Lineage review | New copies are registered | Data architect | On change | Updated `data_lineage` |

## Test cases
| ID | Covers | Test | Expected |
|---|---|---|---|
| T1 | BR-01 | Run sql/01 with reporting date 2026-12-31 | 12 investors |
| T2 | BR-02 | After deletion, run sql/02 | 0 rows |
| T3 | BR-03 | Investor 4 on 2026-06-01 | Name and email replaced, 12 transactions kept |
| T4 | BR-01 | Active investor | Not listed |

## Assumptions and risks
- Retention rules are simplified. Real rules need confirmation by compliance and legal.
- Backups and archives are out of scope here and would need their own lineage entries.
- A platform migration must carry the retention rules and deletion log across, or the gap reappears.
