"""Rules of the booking component. Test IDs match the SRS."""
import threading

import pytest

from app import booking


def race(path, slot, students, book_function):
    """All students try to book the same slot at the same moment."""
    barrier = threading.Barrier(len(students))
    results = []

    def attempt(student):
        db = booking.connect(path)
        try:
            book_function(db, slot, student, barrier)
            results.append("booked")
        except booking.SlotTaken:
            results.append("taken")
        except Exception as error:  # an unexpected error must fail the test
            results.append(repr(error))
        finally:
            db.close()

    threads = [threading.Thread(target=attempt, args=(s,)) for s in students]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    return results


def protected(db, slot, student, barrier):
    barrier.wait()
    booking.book(db, slot, student, "Topic")


def naive(db, slot, student, barrier):
    """Baseline: check first, then insert, with no unique index."""
    taken = db.execute(
        "SELECT 1 FROM bookings WHERE slot_id = ? AND status = 'active'", (slot,)
    ).fetchone()
    barrier.wait()  # everyone has checked before anyone inserts
    if taken:
        raise booking.SlotTaken
    with db:
        db.execute(
            "INSERT INTO bookings(slot_id, student_id, topic) VALUES (?, ?, 'Topic')",
            (slot, student),
        )


def test_at04_only_one_of_50_students_gets_the_slot(path, data):
    results = race(path, data["slot"], data["students"], protected)
    assert results.count("booked") == 1
    assert results.count("taken") == 49


def test_baseline_check_then_insert_double_books(path, data):
    data["db"].execute("DROP INDEX one_active_booking_per_slot")
    data["db"].commit()
    results = race(path, data["slot"], data["students"], naive)
    assert results.count("booked") > 1


def test_at05_cancelled_slot_can_be_booked_again(data):
    first, second = data["students"][:2]
    booking_id = booking.book(data["db"], data["slot"], first, "Topic")
    booking.cancel(data["db"], booking_id, first)
    booking.book(data["db"], data["slot"], second, "Topic")
    assert booking.free_slots(data["db"]) == []


def test_at05_student_cannot_cancel_someone_elses_booking(data):
    owner, other = data["students"][:2]
    booking_id = booking.book(data["db"], data["slot"], owner, "Topic")
    with pytest.raises(booking.NotFound):
        booking.cancel(data["db"], booking_id, other)


def test_teacher_cannot_book_a_slot(data):
    with pytest.raises(booking.NotFound):
        booking.book(data["db"], data["slot"], data["teacher"], "Topic")
