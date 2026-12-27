CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY,
    name          TEXT NOT NULL,
    email         TEXT NOT NULL UNIQUE,       -- stored in lower case
    password_hash TEXT NOT NULL,
    role          TEXT NOT NULL CHECK (role IN ('student', 'teacher')),
    consent_at    TEXT NOT NULL               -- ISO 8601, UTC; consent to data processing
);
CREATE TABLE IF NOT EXISTS slots (
    id         INTEGER PRIMARY KEY,
    teacher_id INTEGER NOT NULL REFERENCES users(id),
    starts_at  TEXT NOT NULL,              -- ISO 8601, UTC
    UNIQUE (teacher_id, starts_at)
);
CREATE TABLE IF NOT EXISTS bookings (
    id         INTEGER PRIMARY KEY,
    slot_id    INTEGER NOT NULL REFERENCES slots(id),
    student_id INTEGER NOT NULL REFERENCES users(id),
    topic      TEXT NOT NULL,
    status     TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'cancelled'))
);
-- ADR-02: at most one ACTIVE booking per slot; cancelled rows stay as history.
CREATE UNIQUE INDEX IF NOT EXISTS one_active_booking_per_slot
    ON bookings(slot_id) WHERE status = 'active';
