# ADR-02. The database prevents double booking

Status: proposed

Context: two requests can both see a slot as free before either one saves (FR-04, NFR-01).

Decision: a unique partial index allows one active booking per slot. The code inserts directly and turns an index violation into the answer 409.

Alternatives: checking in Python before inserting is simple but failed in our baseline test. A lock in Python works only inside one process. A plain unique constraint on the slot would block rebooking after a cancellation.

Trade-off: the rule is in SQL, so developers must look in schema.sql as well as in Python. In return, it holds for every process that writes to the database.

Source: SQLite, "Partial Indexes." [Online]. Available: https://sqlite.org/partialindex.html
