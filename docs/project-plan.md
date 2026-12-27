# Project plan

Capacity 144 h, tasks 114 h, reserve 30 h.

| Task | Requirements | Owner | Hours | Week | Depends on |
|---|---|---|---|---|---|
| T1 Login, roles, consent | FR-01, NFR-03, NFR-04 | Nurbolat Zhumadulla | 12 | 5 | PoC |
| T2 Teacher slot management | FR-02 | Abai Erik | 12 | 5 | PoC |
| T3 Slot list with teacher filter | FR-03, NFR-05 | Abai Erik | 10 | 6 | T2 |
| T4 Booking and cancelling with login | FR-04, FR-05, NFR-01 | Nurbolat Zhumadulla | 10 | 6 | T1 |
| T5 My bookings pages | FR-06 | Abai Erik | 10 | 7 | T1, T4 |
| T6 Email reminders | FR-07 | Nurbolat Zhumadulla | 12 | 7 | T4 |
| T7 CSV export | FR-08 | Abai Erik | 8 | 8 | T5 |
| T8 Deployment and backup | NFR-06 | Nurbolat Zhumadulla | 8 | 8 | T4 |
| T9 Load and access tests | NFR-01, 02, 04 | Both | 12 | 9 | T8 |
| T10 Usability test | NFR-05 | Both | 8 | 9 | T5 |
| T11 Final report and demo | All | Both | 12 | 10 | T9, T10 |


## Schedule

| Week | Dates | Sprint goal | Milestone |
|---|---|---|---|
| 4 | 21-27 Dec | Topic, requirements, design, proof of concept | M1: PA2 submitted |
| 5 | 28 Dec-3 Jan | Sprint 1: T1, T2 | Users can log in; teachers publish slots |
| 6 | 4-10 Jan | Sprint 2: T3, T4 | M2: full booking scenario works |
| 7 | 11-17 Jan | Sprint 3: T5, T6 | All Must requirements done |
| 8 | 18-24 Jan | Sprint 4: T7, T8 | M3: feature freeze, deployed |
| 9 | 25-31 Jan | Sprint 5: T9, T10 | M4: evaluation results recorded |
| 10 | 1-7 Feb | Sprint 6: T11 | M5: final report and demo |

