"""Repeat the 50-student race and count double bookings.
Run: python -m tests.measure_race"""
import tempfile
from pathlib import Path

from app import booking
from tests.helpers import add_user
from tests.test_booking import naive, protected, race

RUNS = 20


def one_run(function, use_index):
    with tempfile.TemporaryDirectory() as folder:
        path = str(Path(folder) / "race.db")
        booking.init_db(path)
        db = booking.connect(path)
        teacher = add_user(db, "Teacher", "teacher")
        students = [add_user(db, f"Student {i}", "student") for i in range(50)]
        slot = booking.add_slot(db, teacher, "2027-01-11T09:00:00Z")
        if not use_index:
            db.execute("DROP INDEX one_active_booking_per_slot")
            db.commit()
        db.close()
        results = race(path, slot, students, function)
        errors = [r for r in results if r not in ("booked", "taken")]
        return results.count("booked"), len(errors)


if __name__ == "__main__":
    for name, function, use_index in (("baseline", naive, False), ("unique index", protected, True)):
        runs = [one_run(function, use_index) for _ in range(RUNS)]
        print(f"{name}: runs with a double booking = {sum(b > 1 for b, _ in runs)}/{RUNS}, "
              f"bookings per slot = {min(b for b, _ in runs)}..{max(b for b, _ in runs)}, "
              f"unexpected errors = {sum(e for _, e in runs)}")
