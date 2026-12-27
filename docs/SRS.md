# Requirements specification

A star marks tests that run in the proof of concept.

## Functional

| ID | Requirement | Priority | Acceptance criterion | Test |
|---|---|---|---|---|
| FR-01 | A user logs in with email and password and gets the student or teacher role | Must | Correct data opens the role's home page; a wrong password is refused | AT-01 |
| FR-02 | A teacher adds and deletes free consultation slots | Must | A new slot appears in the student list; a booked slot cannot be deleted | AT-02 |
| FR-03 | A student sees all free slots | Must | A free slot is listed; a booked slot is not | AT-03* |
| FR-04 | A student books a free slot and enters a topic | Must | First request succeeds; a second request for the slot is refused | AT-04* |
| FR-05 | A student cancels their own booking | Must | The slot is free again; another student's booking cannot be cancelled | AT-05* |
| FR-06 | Students and teachers see their own bookings | Must | The list contains the user's bookings and no others | AT-06 |
| FR-07 | The system emails a reminder 24 hours before a consultation | Should | One email per active booking; none for a cancelled one | AT-07 |
| FR-08 | A teacher exports their bookings to CSV | Could | The file has one row per booking of that teacher | AT-08 |


## Non-functional

| ID | Quality | Requirement and measure | Priority | Test |
|---|---|---|---|---|
| NFR-01 | Integrity | No double booking when 50 students request one slot at once | Must | AT-09* |
| NFR-02 | Performance | 95% of slot-list and booking requests finish within 500 ms with 50 concurrent users | Should | AT-10 |
| NFR-03 | Privacy | Only name, email, role and booking data are stored; passwords are hashed; consent is recorded at registration | Must | AT-11 |
| NFR-04 | Access control | Every request for another user's private data is refused | Must | AT-12 |
| NFR-05 | Usability | Median time to book a slot is at most 60 s on a 360 px wide screen | Should | AT-13 |
| NFR-06 | Recovery | The database is restored from a daily backup within 30 minutes | Should | AT-14 |


## Standards check

| Source | Where it is applied | Applicable? |
|---|---|---|
| ISO/IEC/IEEE 29148 [1] | FR and NFR tables: unique IDs, one testable statement per row, priority, link to a test | Yes, selected guidance; no claim of full conformity |
| ISO/IEC/IEEE 42010 [2] | Section 4: stakeholders and concerns, a view for each concern, recorded decisions | Yes, selected guidance |
| Law of the Republic of Kazakhstan No. 94-V on personal data [3] | NFR-03 and NFR-04: consent, limited data, confidentiality and storage | Yes, names and emails are stored. Details to be confirmed with the supervisor |


## References

1. ISO/IEC/IEEE, "Systems and software engineering - Life cycle processes - Requirements engineering," ISO/IEC/IEEE 29148:2018. [Online]. Available: https://www.iso.org/standard/72089.html
2. ISO/IEC/IEEE, "Software, systems and enterprise - Architecture description," ISO/IEC/IEEE 42010:2022. [Online]. Available: https://www.iso.org/standard/74393.html
3. Republic of Kazakhstan, "On Personal Data and Their Protection," Law No. 94-V, May 21, 2013. [Online]. Available: https://adilet.zan.kz/rus/docs/Z1300000094
