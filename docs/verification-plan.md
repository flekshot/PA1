# Verification and evaluation plan

Targets and baselines are fixed before the experiments.

| Metric | Target | Baseline | Conditions |
|---|---|---|---|
| Double bookings (NFR-01) | 0 in 20 runs | Check-then-insert without the index | 50 threads, one slot, new database for each run |
| 95th percentile response time (NFR-02) | At most 500 ms | The PoC on the same computer | 50 concurrent users for 5 minutes, 500 slots |
| Time to book (NFR-05) | Median at most 60 s | The same people arrange a meeting by chat message | At least 5 students, own phones, same task |
| Must requirements passed | 100% | 4 of 9 have PoC tests now | Acceptance tests on the release version |

