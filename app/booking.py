"""Booking rules. No Flask code here, so the rules can be tested on their own."""
import sqlite3
from pathlib import Path

SCHEMA = Path(__file__).with_name("schema.sql")


class SlotTaken(Exception):
    """The slot already has an active booking."""


class EmailTaken(Exception):
    """Another user already has this email."""


class NotFound(Exception):
    """The slot, user or booking does not exist (or is not yours)."""


def connect(path):
    db = sqlite3.connect(path, timeout=10)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    return db


def init_db(path):
    db = connect(path)
    db.executescript(SCHEMA.read_text(encoding="utf-8"))
    db.close()


def add_user(db, name, role, email, password_hash, consent_at):
    try:
        with db:
            return db.execute(
                """INSERT INTO users(name, role, email, password_hash, consent_at)
                   VALUES (?, ?, ?, ?, ?)""",
                (name, role, email, password_hash, consent_at),
            ).lastrowid
    except sqlite3.IntegrityError as error:
        if "users.email" in str(error):
            raise EmailTaken from error
        raise


def find_user(db, email):
    return db.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()


def get_user(db, user_id):
    return db.execute(
        "SELECT id, name, role FROM users WHERE id = ?", (user_id,)
    ).fetchone()


def add_slot(db, teacher_id, starts_at):
    with db:
        return db.execute(
            "INSERT INTO slots(teacher_id, starts_at) VALUES (?, ?)",
            (teacher_id, starts_at),
        ).lastrowid


def free_slots(db):
    return db.execute(
        """SELECT s.id, s.starts_at, u.name AS teacher
           FROM slots s JOIN users u ON u.id = s.teacher_id
           WHERE NOT EXISTS (SELECT 1 FROM bookings b
                             WHERE b.slot_id = s.id AND b.status = 'active')
           ORDER BY s.starts_at"""
    ).fetchall()


def book(db, slot_id, student_id, topic):
    """Book a slot. We do not check first: the unique index decides who wins."""
    student = db.execute(
        "SELECT 1 FROM users WHERE id = ? AND role = 'student'", (student_id,)
    ).fetchone()
    slot = db.execute("SELECT 1 FROM slots WHERE id = ?", (slot_id,)).fetchone()
    if not student or not slot:
        raise NotFound
    try:
        with db:  # commits on success, rolls back on error
            return db.execute(
                "INSERT INTO bookings(slot_id, student_id, topic) VALUES (?, ?, ?)",
                (slot_id, student_id, topic),
            ).lastrowid
    except sqlite3.IntegrityError as error:
        raise SlotTaken from error


def cancel(db, booking_id, student_id):
    """A student can cancel only their own active booking."""
    with db:
        changed = db.execute(
            """UPDATE bookings SET status = 'cancelled'
               WHERE id = ? AND student_id = ? AND status = 'active'""",
            (booking_id, student_id),
        ).rowcount
    if not changed:
        raise NotFound
