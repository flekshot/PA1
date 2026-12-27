# ADR-01. One Flask application with SQLite

Status: proposed

Context: two developers have six weeks, and the expected load is one department (NFR-02).

Decision: build one Flask application with a SQLite file.

Alternatives: Django with PostgreSQL gives login and stronger concurrent writing, but needs more setup and learning. Separate services scale independently, but add network calls and deployment work that this load does not need.

Trade-off: SQLite allows one writer at a time, which is acceptable for short booking transactions. If AT-10 fails, we move to PostgreSQL; the SQL is kept in booking.py and schema.sql to limit that change.

Source: Pallets, "Flask Documentation." [Online]. Available: https://flask.palletsprojects.com/
